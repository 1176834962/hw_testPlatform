import time
from typing import Any, Dict, List, Optional

_personnel_cache: Dict[str, Any] = {}
_PERSONNEL_CACHE_SECONDS = 1800
_PERSONNEL_CACHE_VERSION = "db-testers-v1"

from fastapi import APIRouter, Depends
from sqlalchemy import case
from sqlalchemy.orm import Session, joinedload

from app.auth import get_current_user
from app.config import settings
from app.database import get_db
from app.models import DocumentItem, PlatformAccount, ProgressStatus, Requirement
from app.schemas import (
    DashboardOverviewOut,
    DashboardPersonnelOut,
    DashboardRequirementCardOut,
    PersonnelMonthCellOut,
    PersonnelTesterRowOut,
    TesterZentaoStatOut,
)
from app.zentao_client import get_zentao_client
from app.zentao_cache import get_execution_index
from app.testers import list_tester_profiles
from app.zentao_personnel import summarize_personnel_monthly
from app.zentao_stats import enrich_requirement_zentao
from app.zentao_testers import get_alias_lookup

router = APIRouter(prefix="/api/dashboard", tags=["数据看板"])

def _card_from_req(req: Requirement, zentao: Dict[str, Any]) -> DashboardRequirementCardOut:
    status_name = req.progress_status.name if req.progress_status else None
    status_color = req.progress_status.color if req.progress_status else None
    by_tester = [
        TesterZentaoStatOut(
            tester_name=item["tester_name"],
            bugs_unclosed=item.get("bugs_unclosed", 0),
            bugs_resolved=item.get("bugs_resolved", 0),
            bugs_closed=item.get("bugs_closed", 0),
        )
        for item in zentao.get("by_tester") or []
    ]
    return DashboardRequirementCardOut(
        id=req.id,
        name=req.name,
        progress_status_name=status_name,
        progress_status_color=status_color,
        testers=req.testers or "",
        submit_test_time=req.submit_test_time,
        online_time=req.online_time,
        iteration_code=zentao.get("iteration_code"),
        zentao_linked=bool(zentao.get("zentao_linked")),
        bugs_unclosed=zentao.get("bugs_unclosed"),
        bugs_resolved=zentao.get("bugs_resolved"),
        bugs_closed=zentao.get("bugs_closed"),
        tester_stats=by_tester,
    )


def _simple_card(req: Requirement) -> DashboardRequirementCardOut:
    return _card_from_req(req, {})


def _fetch_by_status(
    db: Session,
    status_name: str,
    *,
    with_zentao: bool,
    zentao_cache: Dict[str, Any],
    client,
    alias_lookup: Dict[str, str],
    sort_by: str = "online_time",
) -> List[DashboardRequirementCardOut]:
    q = (
        db.query(Requirement)
        .join(ProgressStatus, Requirement.progress_status_id == ProgressStatus.id)
        .options(joinedload(Requirement.progress_status))
        .filter(ProgressStatus.name == status_name)
    )
    if sort_by == "submit_test_time":
        nulls_last = case((Requirement.submit_test_time.is_(None), 1), else_=0)
        q = q.order_by(nulls_last, Requirement.submit_test_time.asc(), Requirement.id.asc())
    else:
        nulls_last = case((Requirement.online_time.is_(None), 1), else_=0)
        q = q.order_by(nulls_last, Requirement.online_time.desc(), Requirement.id.desc())
    items = q.all()
    cards: List[DashboardRequirementCardOut] = []
    for req in items:
        if with_zentao and client and client.configured:
            zentao = enrich_requirement_zentao(
                client,
                req.name,
                req.testers or "",
                settings.zentao_default_project_id,
                zentao_cache,
                alias_lookup=alias_lookup,
            )
            cards.append(_card_from_req(req, zentao))
        else:
            cards.append(_simple_card(req))
    return cards


def _build_personnel(client, db: Session) -> DashboardPersonnelOut:
    profiles = list_tester_profiles(db)
    if not client or not client.configured:
        return DashboardPersonnelOut()

    tester_key = ",".join(p.label for p in profiles)
    cache_key = (
        f"personnel:{settings.zentao_default_project_id}:"
        f"{_PERSONNEL_CACHE_VERSION}:{tester_key}"
    )
    now = time.time()
    cached = _personnel_cache.get(cache_key)
    if cached and now - cached["ts"] < _PERSONNEL_CACHE_SECONDS:
        return DashboardPersonnelOut(**cached["data"])

    alias_lookup = get_alias_lookup(db)
    raw = summarize_personnel_monthly(
        client,
        settings.zentao_default_project_id,
        profiles,
        alias_lookup=alias_lookup,
    )
    rows = [
        PersonnelTesterRowOut(
            tester_name=item["tester_name"],
            by_month=[PersonnelMonthCellOut(**m) for m in item.get("by_month") or []],
            tasks_total=item.get("tasks_total", 0),
            bugs_total=item.get("bugs_total", 0),
            consumed_total=item.get("consumed_total", 0),
        )
        for item in raw.get("rows") or []
    ]
    out = DashboardPersonnelOut(
        zentao_linked=bool(raw.get("zentao_linked")),
        months=raw.get("months") or [],
        rows=rows,
    )
    _personnel_cache[cache_key] = {"ts": now, "data": out.model_dump()}
    return out


@router.get("/overview", response_model=DashboardOverviewOut)
def get_overview(db: Session = Depends(get_db), _=Depends(get_current_user)):
    document_total = db.query(DocumentItem).count()
    platform_total = db.query(PlatformAccount).count()
    client = get_zentao_client()
    zentao_enabled = client.configured
    cache: Dict[str, Any] = {}
    alias_lookup = get_alias_lookup(db)
    if zentao_enabled:
        get_execution_index(client, settings.zentao_default_project_id)

    testing = _fetch_by_status(
        db,
        "测试中",
        with_zentao=True,
        zentao_cache=cache,
        client=client,
        alias_lookup=alias_lookup,
    )
    pending = _fetch_by_status(
        db,
        "待提测",
        with_zentao=False,
        zentao_cache=cache,
        client=client,
        alias_lookup=alias_lookup,
        sort_by="submit_test_time",
    )
    delayed = _fetch_by_status(
        db,
        "延期",
        with_zentao=False,
        zentao_cache=cache,
        client=client,
        alias_lookup=alias_lookup,
    )

    return DashboardOverviewOut(
        document_total=document_total,
        platform_total=platform_total,
        zentao_enabled=zentao_enabled,
        testing_projects=testing,
        pending_submit=pending,
        delayed_projects=delayed,
        personnel=DashboardPersonnelOut(),
    )


def prewarm_personnel_cache() -> None:
    """后台预热人员统计缓存（服务启动或手动触发）。"""
    from app.database import SessionLocal

    client = get_zentao_client()
    if not client.configured:
        return
    db = SessionLocal()
    try:
        _build_personnel(client, db)
    finally:
        db.close()


@router.get("/personnel", response_model=DashboardPersonnelOut)
def get_personnel(db: Session = Depends(get_db), _=Depends(get_current_user)):
    """人员模块统计（禅道全量聚合，首访较慢；结果缓存 30 分钟）。"""
    client = get_zentao_client()
    return _build_personnel(client, db)


@router.get("/stats", response_model=DashboardOverviewOut)
def get_stats(db: Session = Depends(get_db), _=Depends(get_current_user)):
    """与 /overview 相同。"""
    return get_overview(db, _)
