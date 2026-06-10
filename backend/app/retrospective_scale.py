"""复盘规模表：从项目管理 + 禅道自动拉取。"""

from __future__ import annotations

from calendar import monthrange
from datetime import date
from typing import Any, Dict, List, Tuple

from sqlalchemy.orm import Session, joinedload

from app.config import settings
from app.models import ProgressStatus, Requirement
from app.schemas import RetrospectiveScaleRow
from app.zentao_cache import get_execution_index
from app.zentao_client import ZenTaoError, get_zentao_client
from app.zentao_stats import enrich_requirement_zentao
from app.zentao_testers import get_alias_lookup

COMPLETED_STATUS = "测试完毕"
PLANNED_STATUSES = frozenset(
    {"测试中", "待提测", "一轮评审", "二轮评审", "验收中", "延期"}
)


def _month_bounds(year: int, month: int) -> Tuple[date, date]:
    last_day = monthrange(year, month)[1]
    return date(year, month, 1), date(year, month, last_day)


def _parse_year_month(year_month: str) -> Tuple[int, int]:
    year, month = map(int, year_month.split("-"))
    return year, month


def _format_date(value: date | None) -> str:
    if not value:
        return ""
    return value.strftime("%Y/%m/%d")


def _format_testers(testers: str) -> str:
    if not testers:
        return ""
    parts: List[str] = []
    for chunk in testers.replace("，", ",").split(","):
        name = chunk.strip()
        if name:
            parts.append(name)
    return "、".join(parts)


def _bug_count_label(zentao: Dict[str, Any]) -> str:
    if not zentao.get("zentao_linked"):
        return "-"
    unclosed = zentao.get("bugs_unclosed")
    if unclosed is None:
        return "-"
    total = (
        (unclosed or 0)
        + (zentao.get("bugs_resolved") or 0)
        + (zentao.get("bugs_closed") or 0)
    )
    return f"{total}条" if total else "0条"


def fetch_scale_rows(
    year_month: str,
    db: Session,
) -> Tuple[List[RetrospectiveScaleRow], List[RetrospectiveScaleRow]]:
    """
    复盘月份 year_month：
    - 规模表：当月上线且状态为测试完毕
    - 规划表：下月计划上线，或仍处于在途进度状态
    """
    year, month = _parse_year_month(year_month)
    cur_start, cur_end = _month_bounds(year, month)
    if month == 12:
        nxt_start, nxt_end = _month_bounds(year + 1, 1)
    else:
        nxt_start, nxt_end = _month_bounds(year, month + 1)

    requirements = (
        db.query(Requirement)
        .options(joinedload(Requirement.progress_status))
        .all()
    )

    client = get_zentao_client()
    zentao_cache: Dict[str, Any] = {}
    alias_lookup = get_alias_lookup(db)
    project_id = settings.zentao_default_project_id
    zentao_ready = False
    if client.configured:
        try:
            get_execution_index(client, project_id)
            zentao_ready = True
        except ZenTaoError:
            zentao_ready = False

    completed: List[RetrospectiveScaleRow] = []
    planned: List[RetrospectiveScaleRow] = []
    planned_names: set[str] = set()

    for req in requirements:
        status_name = req.progress_status.name if req.progress_status else ""
        online = req.online_time
        zentao: Dict[str, Any] = {}
        if zentao_ready:
            try:
                zentao = enrich_requirement_zentao(
                    client,
                    req.name,
                    req.testers or "",
                    project_id,
                    zentao_cache,
                    alias_lookup=alias_lookup,
                )
            except ZenTaoError:
                zentao = {}
        row_kwargs = {
            "project_name": req.name,
            "online_time": _format_date(online),
            "participants": _format_testers(req.testers or ""),
            "bug_count": _bug_count_label(zentao),
        }

        if (
            status_name == COMPLETED_STATUS
            and online
            and cur_start <= online <= cur_end
        ):
            completed.append(RetrospectiveScaleRow(**row_kwargs, status="已上线"))
            continue

        in_next_month = bool(online and nxt_start <= online <= nxt_end)
        in_active = status_name in PLANNED_STATUSES
        if in_next_month or in_active:
            if req.name in planned_names:
                continue
            planned_names.add(req.name)
            planned.append(
                RetrospectiveScaleRow(
                    **row_kwargs,
                    status=status_name or "待提测",
                )
            )

    completed.sort(key=lambda r: r.online_time or "", reverse=True)
    planned.sort(key=lambda r: (0 if r.online_time else 1, r.online_time or "9999/99/99"))

    return completed, planned
