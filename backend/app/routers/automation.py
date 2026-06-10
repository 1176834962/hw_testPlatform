from __future__ import annotations

import io
import json
import zipfile
from datetime import datetime
from pathlib import Path
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import FileResponse, StreamingResponse
from sqlalchemy import func, or_
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user, get_edit_user
from app.automation_constants import (
    ACTIONS,
    APP_PACKAGES,
    APP_PRESET_OPTIONS,
    DEFAULT_ACTION_BY_ELEMENT,
    ELEMENT_TYPES,
    PLATFORMS,
    RUN_STATUSES,
    STEP_TYPES,
    SWIPE_DIRECTIONS,
    VALID_RUN_STATUSES,
)
from app.database import get_db
from app.models import AutomationProject, AutomationProjectRun, AutomationProjectStep, LocatorEntry, LocatorSheet
from app.schemas import (
    AutomationMetaOut,
    AutomationProjectCreate,
    AutomationProjectDetailOut,
    AutomationProjectOut,
    AutomationProjectRunCreate,
    AutomationProjectRunDetailOut,
    AutomationProjectRunOut,
    AutomationProjectRunUpdate,
    AutomationRunStepLogOut,
    AutomationProjectStepCreate,
    AutomationProjectStepOut,
    AutomationProjectStepUpdate,
    LocatorEntryCreate,
    LocatorEntryOut,
    LocatorEntryPickerOut,
    LocatorEntryUpdate,
    LocatorSheetCreate,
    LocatorSheetDetailOut,
    LocatorSheetOut,
    ReorderBody,
)

router = APIRouter(prefix="/api/automation", tags=["自动化"])

PROJECT_ROOT = Path(__file__).resolve().parents[3]
LOCATOR_AGENT_DIR = PROJECT_ROOT / "locator_agent"
LOCATOR_PACKAGE_FILES = (
    "__init__.py",
    "server.py",
    "executor.py",
    "adb_util.py",
    "image_locator.py",
    "device_input.py",
    "vision_util.py",
    "failure_capture.py",
    "requirements.txt",
    "start.sh",
)

VALID_ELEMENT_TYPES = {x["value"] for x in ELEMENT_TYPES}
VALID_PLATFORMS = {x["value"] for x in PLATFORMS}
VALID_STEP_TYPES = {x["value"] for x in STEP_TYPES}
VALID_ACTIONS = {x["value"] for x in ACTIONS}


def _next_sort_order(db: Session, model, **filters: int) -> int:
    row = (
        db.query(model)
        .filter_by(**filters)
        .order_by(model.sort_order.desc(), model.id.desc())
        .first()
    )
    return (row.sort_order + 1) if row else 0


def _apply_reorder(db: Session, rows: List, ordered_ids: List[int]) -> None:
    if not ordered_ids:
        return
    by_id = {row.id: row for row in rows}
    if set(ordered_ids) != set(by_id.keys()):
        raise HTTPException(status_code=400, detail="排序 ID 列表与当前项不匹配")
    for index, item_id in enumerate(ordered_ids):
        by_id[item_id].sort_order = index


def _sheet_to_out(sheet: LocatorSheet, entry_count: Optional[int] = None) -> LocatorSheetOut:
    count = entry_count
    if count is None:
        count = len(sheet.entries) if sheet.entries is not None else 0
    return LocatorSheetOut(
        id=sheet.id,
        name=sheet.name,
        description=sheet.description or "",
        remark=sheet.remark or "",
        entry_count=count,
        created_at=sheet.created_at,
        updated_at=sheet.updated_at,
    )


def _validate_element_type(value: str) -> str:
    if value not in VALID_ELEMENT_TYPES:
        raise HTTPException(status_code=400, detail="无效的元素类型")
    return value


def _validate_platform(value: str) -> str:
    if value not in VALID_PLATFORMS:
        raise HTTPException(status_code=400, detail="无效的所属端")
    return value


def _validate_step_type(value: str) -> str:
    if value not in VALID_STEP_TYPES:
        raise HTTPException(status_code=400, detail="无效的步骤类型")
    return value


def _validate_action(value: str) -> None:
    if value and value not in VALID_ACTIONS:
        raise HTTPException(status_code=400, detail="无效的操作类型")


def _parse_params(raw: str) -> dict:
    try:
        data = json.loads(raw or "{}")
        return data if isinstance(data, dict) else {}
    except json.JSONDecodeError:
        raise HTTPException(status_code=400, detail="params_json 必须是合法 JSON 对象")


def _validate_step_payload(
    db: Session,
    *,
    step_type: str,
    locator_entry_id: Optional[int],
    action: str,
    params: dict,
) -> None:
    step_type = _validate_step_type(step_type)
    if step_type == "use_locator":
        if not locator_entry_id:
            raise HTTPException(status_code=400, detail="使用定位步骤必须选择定位项")
        entry = db.query(LocatorEntry).filter(LocatorEntry.id == locator_entry_id).first()
        if not entry:
            raise HTTPException(status_code=404, detail="定位项不存在")
        if not action:
            action = DEFAULT_ACTION_BY_ELEMENT.get(entry.element_type or "other", "click")
        _validate_action(action)
        if action == "input" and not str(params.get("text", "")).strip():
            raise HTTPException(status_code=400, detail="输入操作需填写文本内容")
        if action == "swipe" and params.get("direction") not in {d["value"] for d in SWIPE_DIRECTIONS}:
            raise HTTPException(status_code=400, detail="滑动操作需选择方向")
        return
    if step_type == "open_app":
        app_key = params.get("app_key")
        if app_key not in APP_PACKAGES:
            raise HTTPException(status_code=400, detail="请选择 App")
        return
    if step_type == "wait":
        seconds = params.get("seconds")
        if seconds is None or float(seconds) <= 0:
            raise HTTPException(status_code=400, detail="等待步骤需填写大于 0 的秒数")
        return
    if step_type == "assert":
        if not locator_entry_id:
            raise HTTPException(status_code=400, detail="断言步骤需选择定位项")
        entry = db.query(LocatorEntry).filter(LocatorEntry.id == locator_entry_id).first()
        if not entry:
            raise HTTPException(status_code=404, detail="定位项不存在")
        if not (entry.template_image or "").strip():
            raise HTTPException(
                status_code=400,
                detail="断言需定位项已保存图像模板，请在定位集详情中重新截取并保存",
            )
        return


def _step_to_out(step: AutomationProjectStep) -> AutomationProjectStepOut:
    entry = step.locator_entry
    sheet_name = entry.sheet.name if entry and entry.sheet else ""
    return AutomationProjectStepOut(
        id=step.id,
        project_id=step.project_id,
        sort_order=step.sort_order,
        step_type=step.step_type,
        locator_entry_id=step.locator_entry_id,
        action=step.action or "",
        params_json=step.params_json or "{}",
        remark=step.remark or "",
        locator_name=entry.name if entry else "",
        locator_sheet_name=sheet_name,
        locator_text=entry.locator if entry else "",
        locator_template_image=entry.template_image if entry else "",
        element_type=entry.element_type if entry else "",
        platform=entry.platform if entry else "",
        created_at=step.created_at,
        updated_at=step.updated_at,
    )


def _summarize_step(step: AutomationProjectStepOut) -> str:
    action_labels = {a["value"]: a["label"] for a in ACTIONS}
    app_labels = {a["value"]: a["label"] for a in APP_PRESET_OPTIONS}
    if step.step_type == "use_locator":
        action = action_labels.get(step.action, step.action)
        ref = (
            f"[{step.locator_sheet_name}] {step.locator_name}"
            if step.locator_sheet_name
            else step.locator_name
        )
        params = json.loads(step.params_json or "{}")
        extra = ""
        if step.action == "input" and params.get("text"):
            extra = f"：{params['text']}"
        if step.action == "swipe" and params.get("direction"):
            extra = f"：{params['direction']}"
        return f"{action} {ref}{extra}"
    if step.step_type == "open_app":
        params = json.loads(step.params_json or "{}")
        app_label = app_labels.get(params.get("app_key", ""), params.get("app_key", ""))
        return f"打开 App → {app_label}"
    if step.step_type == "wait":
        params = json.loads(step.params_json or "{}")
        return f"等待 {params.get('seconds', 0)} 秒"
    if step.step_type == "assert":
        ref = (
            f"[{step.locator_sheet_name}] {step.locator_name}"
            if step.locator_sheet_name
            else step.locator_name
        )
        return f"断言画面包含图像 → {ref}" if ref else "断言画面包含图像"
    return step.step_type


def _load_project_steps(db: Session, project_id: int) -> List[AutomationProjectStep]:
    return (
        db.query(AutomationProjectStep)
        .options(
            joinedload(AutomationProjectStep.locator_entry).joinedload(LocatorEntry.sheet)
        )
        .filter(AutomationProjectStep.project_id == project_id)
        .order_by(AutomationProjectStep.sort_order, AutomationProjectStep.id)
        .all()
    )


def _build_run_snapshots(steps: List[AutomationProjectStep]) -> tuple[str, str]:
    snapshot = []
    logs = []
    for index, step in enumerate(steps):
        step_out = _step_to_out(step)
        step_data = step_out.model_dump(mode="json")
        step_data["sort_order"] = index
        snapshot.append(step_data)
        logs.append(
            {
                "step_id": step.id,
                "step_type": step.step_type,
                "summary": _summarize_step(step_out),
                "status": "pending",
                "message": "",
            }
        )
    return (
        json.dumps(snapshot, ensure_ascii=False),
        json.dumps(logs, ensure_ascii=False),
    )


def _parse_step_logs(raw: str) -> List[AutomationRunStepLogOut]:
    try:
        data = json.loads(raw or "[]")
        if not isinstance(data, list):
            return []
        return [AutomationRunStepLogOut.model_validate(item) for item in data]
    except (json.JSONDecodeError, ValueError):
        return []


def _parse_steps_snapshot(raw: str) -> List[AutomationProjectStepOut]:
    try:
        data = json.loads(raw or "[]")
        if not isinstance(data, list):
            return []
        return [AutomationProjectStepOut.model_validate(item) for item in data]
    except (json.JSONDecodeError, ValueError):
        return []


def _project_to_out(
    project: AutomationProject,
    step_count: Optional[int] = None,
) -> AutomationProjectOut:
    count = step_count
    if count is None:
        count = len(project.steps) if project.steps is not None else 0
    return AutomationProjectOut(
        id=project.id,
        name=project.name,
        description=project.description or "",
        remark=project.remark or "",
        step_count=count,
        created_at=project.created_at,
        updated_at=project.updated_at,
    )


def _run_to_out(run: AutomationProjectRun, project_name: str = "") -> AutomationProjectRunOut:
    name = run.project_name or project_name or (run.project.name if run.project else "")
    step_count = len(_parse_steps_snapshot(run.steps_snapshot_json or "[]"))
    started = run.started_at or run.created_at
    return AutomationProjectRunOut(
        id=run.id,
        project_id=run.project_id,
        project_name=name,
        started_at=started,
        finished_at=run.finished_at,
        status=run.status,
        created_by=run.created_by or "",
        remark=run.remark or "",
        result_message=run.result_message or "",
        failure_step_index=int(run.failure_step_index or 0),
        has_failure_screenshot=bool((run.failure_screenshot or "").strip()),
        step_count=step_count,
        created_at=run.created_at,
        updated_at=run.updated_at,
    )


def _run_to_detail(run: AutomationProjectRun, project_name: str = "") -> AutomationProjectRunDetailOut:
    base = _run_to_out(run, project_name)
    return AutomationProjectRunDetailOut(
        **base.model_dump(),
        steps_snapshot=_parse_steps_snapshot(run.steps_snapshot_json or "[]"),
        step_logs=_parse_step_logs(run.step_logs_json or "[]"),
        failure_screenshot=run.failure_screenshot or "",
    )


@router.get("/meta", response_model=AutomationMetaOut)
def get_meta(_=Depends(get_current_user)):
    return AutomationMetaOut(
        element_types=ELEMENT_TYPES,
        platforms=PLATFORMS,
        step_types=STEP_TYPES,
        actions=ACTIONS,
        swipe_directions=SWIPE_DIRECTIONS,
        app_presets=APP_PRESET_OPTIONS,
        run_statuses=RUN_STATUSES,
    )


@router.get("/locator-agent/package.zip")
def download_locator_agent_package():
    """本机助手安装包（公开下载，供 bootstrap 脚本拉取）。"""
    if not LOCATOR_AGENT_DIR.is_dir():
        raise HTTPException(status_code=500, detail="locator_agent 目录不存在")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for name in LOCATOR_PACKAGE_FILES:
            path = LOCATOR_AGENT_DIR / name
            if not path.is_file():
                continue
            zf.write(path, f"locator_agent/{name}")
    buffer.seek(0)
    return StreamingResponse(
        buffer,
        media_type="application/zip",
        headers={"Content-Disposition": 'attachment; filename="locator-agent.zip"'},
    )


@router.get("/locator-agent/bootstrap.sh")
def download_locator_bootstrap_sh():
    path = LOCATOR_AGENT_DIR / "bootstrap.sh"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="bootstrap.sh 不存在")
    return FileResponse(path, media_type="text/plain; charset=utf-8", filename="bootstrap.sh")


@router.get("/locator-agent/bootstrap.bat")
def download_locator_bootstrap_bat():
    path = LOCATOR_AGENT_DIR / "bootstrap.bat"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="bootstrap.bat 不存在")
    return FileResponse(path, media_type="application/octet-stream", filename="bootstrap.bat")


# --- 定位集 ---


@router.get("/locator-sheets", response_model=List[LocatorSheetOut])
def list_locator_sheets(
    keyword: str = Query(""),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = db.query(LocatorSheet)
    if keyword:
        q = q.filter(
            or_(
                LocatorSheet.name.contains(keyword),
                LocatorSheet.description.contains(keyword),
            )
        )
    rows = q.order_by(LocatorSheet.sort_order, LocatorSheet.id).all()
    counts = dict(
        db.query(LocatorEntry.sheet_id, func.count(LocatorEntry.id))
        .group_by(LocatorEntry.sheet_id)
        .all()
    )
    return [_sheet_to_out(row, counts.get(row.id, 0)) for row in rows]


@router.get("/locator-entries", response_model=List[LocatorEntryPickerOut])
def list_locator_entries_for_picker(
    keyword: str = Query(""),
    platform: str = Query(""),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = (
        db.query(LocatorEntry, LocatorSheet.name.label("sheet_name"))
        .join(LocatorSheet, LocatorEntry.sheet_id == LocatorSheet.id)
    )
    if keyword:
        q = q.filter(
            or_(
                LocatorEntry.name.contains(keyword),
                LocatorEntry.locator.contains(keyword),
                LocatorSheet.name.contains(keyword),
            )
        )
    if platform:
        q = q.filter(LocatorEntry.platform == platform)
    rows = q.order_by(LocatorSheet.sort_order, LocatorEntry.sort_order, LocatorEntry.id).all()
    result: List[LocatorEntryPickerOut] = []
    for entry, sheet_name in rows:
        item = LocatorEntryOut.model_validate(entry)
        result.append(LocatorEntryPickerOut(**item.model_dump(), sheet_name=sheet_name))
    return result


@router.post("/locator-sheets", response_model=LocatorSheetOut)
def create_locator_sheet(
    body: LocatorSheetCreate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    name = body.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="名称不能为空")
    item = LocatorSheet(
        name=name,
        description=(body.description or "").strip(),
        sort_order=_next_sort_order(db, LocatorSheet),
        remark=(body.remark or "").strip(),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return _sheet_to_out(item, 0)


@router.get("/locator-sheets/{sheet_id}", response_model=LocatorSheetDetailOut)
def get_locator_sheet(
    sheet_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    sheet = (
        db.query(LocatorSheet)
        .options(joinedload(LocatorSheet.entries))
        .filter(LocatorSheet.id == sheet_id)
        .first()
    )
    if not sheet:
        raise HTTPException(status_code=404, detail="定位集不存在")
    base = _sheet_to_out(sheet, len(sheet.entries))
    return LocatorSheetDetailOut(
        **base.model_dump(),
        entries=[LocatorEntryOut.model_validate(e) for e in sorted(sheet.entries, key=lambda e: (e.sort_order, e.id))],
    )


@router.delete("/locator-sheets/{sheet_id}")
def delete_locator_sheet(
    sheet_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    sheet = db.query(LocatorSheet).filter(LocatorSheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="定位集不存在")
    db.delete(sheet)
    db.commit()
    return {"ok": True}


@router.post("/locator-sheets/{sheet_id}/entries", response_model=LocatorEntryOut)
def create_locator_entry(
    sheet_id: int,
    body: LocatorEntryCreate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    sheet = db.query(LocatorSheet).filter(LocatorSheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="定位集不存在")
    name = body.name.strip()
    locator = body.locator.strip()
    if not name:
        raise HTTPException(status_code=400, detail="名称不能为空")
    if not locator:
        raise HTTPException(status_code=400, detail="定位不能为空")
    entry = LocatorEntry(
        sheet_id=sheet_id,
        name=name,
        locator=locator,
        element_type=_validate_element_type(body.element_type or "other"),
        platform=_validate_platform(body.platform or "other"),
        sort_order=_next_sort_order(db, LocatorEntry, sheet_id=sheet_id),
        remark=(body.remark or "").strip(),
        template_image=(body.template_image or "").strip(),
    )
    db.add(entry)
    db.commit()
    db.refresh(entry)
    return entry


@router.patch("/locator-sheets/{sheet_id}/entries/{entry_id}", response_model=LocatorEntryOut)
def update_locator_entry(
    sheet_id: int,
    entry_id: int,
    body: LocatorEntryUpdate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    entry = (
        db.query(LocatorEntry)
        .filter(LocatorEntry.id == entry_id, LocatorEntry.sheet_id == sheet_id)
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail="定位项不存在")
    data = body.model_dump(exclude_unset=True)
    if "name" in data and not (data["name"] or "").strip():
        raise HTTPException(status_code=400, detail="名称不能为空")
    if "locator" in data and not (data["locator"] or "").strip():
        raise HTTPException(status_code=400, detail="定位不能为空")
    if "element_type" in data:
        data["element_type"] = _validate_element_type(data["element_type"] or "other")
    if "platform" in data:
        data["platform"] = _validate_platform(data["platform"] or "other")
    for k, v in data.items():
        if isinstance(v, str):
            v = v.strip()
        setattr(entry, k, v)
    db.commit()
    db.refresh(entry)
    return entry


@router.delete("/locator-sheets/{sheet_id}/entries/{entry_id}")
def delete_locator_entry(
    sheet_id: int,
    entry_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    entry = (
        db.query(LocatorEntry)
        .filter(LocatorEntry.id == entry_id, LocatorEntry.sheet_id == sheet_id)
        .first()
    )
    if not entry:
        raise HTTPException(status_code=404, detail="定位项不存在")
    db.delete(entry)
    db.commit()
    return {"ok": True}


@router.post("/locator-sheets/{sheet_id}/entries/reorder")
def reorder_locator_entries(
    sheet_id: int,
    body: ReorderBody,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    sheet = db.query(LocatorSheet).filter(LocatorSheet.id == sheet_id).first()
    if not sheet:
        raise HTTPException(status_code=404, detail="定位集不存在")
    rows = db.query(LocatorEntry).filter(LocatorEntry.sheet_id == sheet_id).all()
    _apply_reorder(db, rows, body.ids)
    db.commit()
    return {"ok": True}


# --- 自动化项目 ---


@router.get("/projects", response_model=List[AutomationProjectOut])
def list_projects(
    keyword: str = Query(""),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = db.query(AutomationProject)
    if keyword:
        q = q.filter(
            or_(
                AutomationProject.name.contains(keyword),
                AutomationProject.description.contains(keyword),
            )
        )
    rows = q.order_by(AutomationProject.sort_order, AutomationProject.id).all()
    counts = dict(
        db.query(AutomationProjectStep.project_id, func.count(AutomationProjectStep.id))
        .group_by(AutomationProjectStep.project_id)
        .all()
    )
    return [
        _project_to_out(row, counts.get(row.id, 0))
        for row in rows
    ]


@router.post("/projects", response_model=AutomationProjectOut)
def create_project(
    body: AutomationProjectCreate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    name = body.name.strip()
    if not name:
        raise HTTPException(status_code=400, detail="名称不能为空")
    item = AutomationProject(
        name=name,
        description=(body.description or "").strip(),
        sort_order=_next_sort_order(db, AutomationProject),
        remark=(body.remark or "").strip(),
    )
    db.add(item)
    db.commit()
    db.refresh(item)
    return _project_to_out(item, 0)


@router.get("/projects/{project_id}", response_model=AutomationProjectDetailOut)
def get_project(
    project_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    project = (
        db.query(AutomationProject)
        .options(
            joinedload(AutomationProject.steps)
            .joinedload(AutomationProjectStep.locator_entry)
            .joinedload(LocatorEntry.sheet)
        )
        .filter(AutomationProject.id == project_id)
        .first()
    )
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    base = _project_to_out(project, len(project.steps))
    return AutomationProjectDetailOut(
        **base.model_dump(),
        steps=[_step_to_out(s) for s in project.steps],
    )


@router.delete("/projects/{project_id}")
def delete_project(
    project_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    project = db.query(AutomationProject).filter(AutomationProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    db.delete(project)
    db.commit()
    return {"ok": True}


@router.post("/projects/{project_id}/steps", response_model=AutomationProjectStepOut)
def create_project_step(
    project_id: int,
    body: AutomationProjectStepCreate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    project = db.query(AutomationProject).filter(AutomationProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    params = _parse_params(body.params_json)
    action = body.action or ""
    _validate_step_payload(
        db,
        step_type=body.step_type,
        locator_entry_id=body.locator_entry_id,
        action=action,
        params=params,
    )
    if body.step_type == "use_locator" and not action and body.locator_entry_id:
        entry = db.query(LocatorEntry).filter(LocatorEntry.id == body.locator_entry_id).first()
        action = DEFAULT_ACTION_BY_ELEMENT.get(entry.element_type or "other", "click")
    step = AutomationProjectStep(
        project_id=project_id,
        sort_order=_next_sort_order(db, AutomationProjectStep, project_id=project_id),
        step_type=body.step_type,
        locator_entry_id=body.locator_entry_id,
        action=action,
        params_json=json.dumps(params, ensure_ascii=False),
        remark=(body.remark or "").strip(),
    )
    db.add(step)
    db.commit()
    db.refresh(step)
    step = (
        db.query(AutomationProjectStep)
        .options(joinedload(AutomationProjectStep.locator_entry).joinedload(LocatorEntry.sheet))
        .filter(AutomationProjectStep.id == step.id)
        .first()
    )
    return _step_to_out(step)


@router.patch("/projects/{project_id}/steps/{step_id}", response_model=AutomationProjectStepOut)
def update_project_step(
    project_id: int,
    step_id: int,
    body: AutomationProjectStepUpdate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    step = (
        db.query(AutomationProjectStep)
        .options(joinedload(AutomationProjectStep.locator_entry).joinedload(LocatorEntry.sheet))
        .filter(AutomationProjectStep.id == step_id, AutomationProjectStep.project_id == project_id)
        .first()
    )
    if not step:
        raise HTTPException(status_code=404, detail="步骤不存在")
    data = body.model_dump(exclude_unset=True)
    step_type = data.get("step_type", step.step_type)
    locator_entry_id = data.get("locator_entry_id", step.locator_entry_id)
    action = data.get("action", step.action or "")
    params_raw = data.get("params_json", step.params_json or "{}")
    params = _parse_params(params_raw)
    _validate_step_payload(
        db,
        step_type=step_type,
        locator_entry_id=locator_entry_id,
        action=action,
        params=params,
    )
    for k, v in data.items():
        if k == "params_json":
            setattr(step, k, json.dumps(params, ensure_ascii=False))
        elif isinstance(v, str):
            setattr(step, k, v.strip())
        else:
            setattr(step, k, v)
    db.commit()
    db.refresh(step)
    return _step_to_out(step)


@router.delete("/projects/{project_id}/steps/{step_id}")
def delete_project_step(
    project_id: int,
    step_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    step = (
        db.query(AutomationProjectStep)
        .filter(AutomationProjectStep.id == step_id, AutomationProjectStep.project_id == project_id)
        .first()
    )
    if not step:
        raise HTTPException(status_code=404, detail="步骤不存在")
    db.delete(step)
    db.commit()
    return {"ok": True}


@router.post("/projects/{project_id}/steps/reorder")
def reorder_project_steps(
    project_id: int,
    body: ReorderBody,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    project = db.query(AutomationProject).filter(AutomationProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    rows = db.query(AutomationProjectStep).filter(AutomationProjectStep.project_id == project_id).all()
    _apply_reorder(db, rows, body.ids)
    db.commit()
    return {"ok": True}


# --- 运行记录 ---


@router.get("/runs", response_model=List[AutomationProjectRunOut])
def list_runs(
    keyword: str = Query(""),
    project_id: int = Query(0),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = db.query(AutomationProjectRun).join(
        AutomationProject, AutomationProjectRun.project_id == AutomationProject.id
    )
    if keyword:
        q = q.filter(
            or_(
                AutomationProject.name.contains(keyword),
                AutomationProjectRun.project_name.contains(keyword),
                AutomationProjectRun.created_by.contains(keyword),
            )
        )
    if project_id:
        q = q.filter(AutomationProjectRun.project_id == project_id)
    rows = q.order_by(AutomationProjectRun.started_at.desc(), AutomationProjectRun.id.desc()).all()
    return [_run_to_out(row) for row in rows]


@router.get("/runs/{run_id}", response_model=AutomationProjectRunDetailOut)
def get_run(
    run_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    run = (
        db.query(AutomationProjectRun)
        .options(joinedload(AutomationProjectRun.project))
        .filter(AutomationProjectRun.id == run_id)
        .first()
    )
    if not run:
        raise HTTPException(status_code=404, detail="运行记录不存在")
    return _run_to_detail(run)


@router.post("/projects/{project_id}/runs", response_model=AutomationProjectRunDetailOut)
def trigger_project_run(
    project_id: int,
    body: AutomationProjectRunCreate,
    db: Session = Depends(get_db),
    user=Depends(get_edit_user),
):
    project = db.query(AutomationProject).filter(AutomationProject.id == project_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="项目不存在")
    steps = _load_project_steps(db, project_id)
    if not steps:
        raise HTTPException(status_code=400, detail="项目暂无步骤，请先添加步骤")
    snapshot_json, logs_json = _build_run_snapshots(steps)
    now = datetime.utcnow()
    run = AutomationProjectRun(
        project_id=project_id,
        project_name=project.name,
        started_at=now,
        status="pending",
        created_by=user.username if user else "",
        remark=(body.remark or "").strip(),
        result_message="运行已创建",
        steps_snapshot_json=snapshot_json,
        step_logs_json=logs_json,
    )
    db.add(run)
    db.commit()
    db.refresh(run)
    return _run_to_detail(run, project.name)


@router.patch("/runs/{run_id}", response_model=AutomationProjectRunDetailOut)
def update_run(
    run_id: int,
    body: AutomationProjectRunUpdate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    run = (
        db.query(AutomationProjectRun)
        .options(joinedload(AutomationProjectRun.project))
        .filter(AutomationProjectRun.id == run_id)
        .first()
    )
    if not run:
        raise HTTPException(status_code=404, detail="运行记录不存在")
    data = body.model_dump(exclude_unset=True)
    if "status" in data and data["status"] not in VALID_RUN_STATUSES:
        raise HTTPException(status_code=400, detail="无效的运行状态")
    for key, value in data.items():
        if isinstance(value, str):
            value = value.strip()
        setattr(run, key, value)
    db.commit()
    db.refresh(run)
    return _run_to_detail(run)


@router.delete("/runs/{run_id}")
def delete_run(
    run_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    run = db.query(AutomationProjectRun).filter(AutomationProjectRun.id == run_id).first()
    if not run:
        raise HTTPException(status_code=404, detail="运行记录不存在")
    db.delete(run)
    db.commit()
    return {"ok": True}


@router.delete("/runs")
def clear_runs(
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    deleted = db.query(AutomationProjectRun).delete(synchronize_session=False)
    db.commit()
    return {"ok": True, "deleted": deleted}
