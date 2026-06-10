from typing import Any, Dict, List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user, get_edit_user
from app.config import settings
from app.database import get_db
from app.models import Requirement
from app.requirement_dates import apply_align_to_requirement
from app.status_order import order_requirements_by_workflow
from app.schemas import RequirementCreate, RequirementOut, RequirementUpdate
from app.zentao_cache import get_execution_index
from app.zentao_client import get_zentao_client
from app.zentao_links import resolve_requirement_zentao_link

router = APIRouter(prefix="/api/requirements", tags=["需求统筹"])


def _to_out(req: Requirement, zentao: Optional[Dict[str, Any]] = None) -> RequirementOut:
    data = RequirementOut.model_validate(req)
    if req.progress_status:
        data.progress_status_name = req.progress_status.name
        data.progress_status_color = req.progress_status.color
    if zentao:
        data.iteration_code = zentao.get("iteration_code")
        data.zentao_execution_id = zentao.get("zentao_execution_id")
        data.zentao_url = zentao.get("zentao_url")
        data.zentao_linked = bool(zentao.get("zentao_linked"))
    return data


def _to_out_list(items: List[Requirement]) -> List[RequirementOut]:
    client = get_zentao_client()
    cache: Dict[str, Any] = {}
    pid = settings.zentao_default_project_id
    if client.configured:
        get_execution_index(client, pid)
    return [
        _to_out(
            req,
            resolve_requirement_zentao_link(client, req.name, pid, cache),
        )
        for req in items
    ]


def _query(db: Session):
    return db.query(Requirement).options(joinedload(Requirement.progress_status))


def _filter_by_tester(q, tester: str):
    """按测试人员筛选（testers 字段为逗号/顿号分隔的姓名）。"""
    name = (tester or "").strip()
    if not name:
        return q
    return q.filter(
        or_(
            Requirement.testers == name,
            Requirement.testers.like(f"{name},%"),
            Requirement.testers.like(f"%,{name},%"),
            Requirement.testers.like(f"%,{name}"),
            Requirement.testers.like(f"{name}，%"),
            Requirement.testers.like(f"%，{name}，%"),
            Requirement.testers.like(f"%，{name}"),
        )
    )


def _list_filtered(db: Session, *, keyword: str = "", tester: str = ""):
    q = _query(db)
    if keyword:
        q = q.filter(Requirement.name.contains(keyword))
    q = _filter_by_tester(q, tester)
    return order_requirements_by_workflow(q).all()


@router.get("", response_model=List[RequirementOut])
def list_requirements(
    keyword: str = Query("", description="搜索需求名称"),
    tester: str = Query("", description="按测试人员筛选（显示名）"),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    items = _list_filtered(db, keyword=keyword, tester=tester)
    return _to_out_list(items)


@router.get("/public", response_model=List[RequirementOut])
def list_requirements_public(
    keyword: str = Query(""),
    tester: str = Query("", description="按测试人员筛选"),
    db: Session = Depends(get_db),
):
    """公开只读访问，无需登录"""
    items = _list_filtered(db, keyword=keyword, tester=tester)
    return _to_out_list(items)


@router.post("", response_model=RequirementOut)
def create_requirement(
    body: RequirementCreate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    req = Requirement(**body.model_dump())
    apply_align_to_requirement(req)
    db.add(req)
    db.commit()
    db.refresh(req)
    req = _query(db).filter(Requirement.id == req.id).first()
    client = get_zentao_client()
    zentao = resolve_requirement_zentao_link(
        client, req.name, settings.zentao_default_project_id, {}
    )
    return _to_out(req, zentao)


@router.patch("/{req_id}", response_model=RequirementOut)
def update_requirement(
    req_id: int,
    body: RequirementUpdate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    req = _query(db).filter(Requirement.id == req_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="需求不存在")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(req, k, v)
    apply_align_to_requirement(req)
    db.commit()
    db.refresh(req)
    req = _query(db).filter(Requirement.id == req_id).first()
    client = get_zentao_client()
    zentao = resolve_requirement_zentao_link(
        client, req.name, settings.zentao_default_project_id, {}
    )
    return _to_out(req, zentao)


@router.delete("/{req_id}")
def delete_requirement(
    req_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    req = db.query(Requirement).filter(Requirement.id == req_id).first()
    if not req:
        raise HTTPException(status_code=404, detail="需求不存在")
    db.delete(req)
    db.commit()
    return {"ok": True}
