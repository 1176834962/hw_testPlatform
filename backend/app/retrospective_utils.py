"""复盘文档 JSON 序列化与月份标签。"""

from __future__ import annotations

import json
from typing import Any

from app.models import MonthlyRetrospective
from app.schemas import RetrospectiveOut, RetrospectiveScaleRow

_CN_MONTHS = (
    "",
    "一",
    "二",
    "三",
    "四",
    "五",
    "六",
    "七",
    "八",
    "九",
    "十",
    "十一",
    "十二",
)


def cn_month_label(month: int) -> str:
    if 1 <= month <= 12:
        return f"{_CN_MONTHS[month]}月"
    return f"{month}月"


def scale_labels_for(year_month: str) -> tuple[str, str]:
    """复盘月份 year_month 对应：当月规模表、下月规划表标签。"""
    year, month = map(int, year_month.split("-"))
    completed = cn_month_label(month)
    next_month = month + 1
    next_year = year
    if next_month > 12:
        next_month = 1
        next_year += 1
    planned = cn_month_label(next_month)
    return f"{completed}规模表", f"{planned}规划表"


def _parse_rows(raw: str) -> list[RetrospectiveScaleRow]:
    try:
        data = json.loads(raw or "[]")
    except json.JSONDecodeError:
        return []
    if not isinstance(data, list):
        return []
    return [RetrospectiveScaleRow(**row) for row in data if isinstance(row, dict)]


def _parse_strings(raw: str) -> list[str]:
    try:
        data = json.loads(raw or "[]")
    except json.JSONDecodeError:
        return []
    if not isinstance(data, list):
        return []
    return [str(item) for item in data if str(item).strip()]


def dump_rows(rows: list) -> str:
    out = []
    for r in rows:
        if hasattr(r, "model_dump"):
            out.append(r.model_dump())
        elif isinstance(r, dict):
            out.append(r)
    return json.dumps(out, ensure_ascii=False)


def dump_strings(items: list[str]) -> str:
    return json.dumps([s for s in items if s.strip()], ensure_ascii=False)


def to_retrospective_out(item: MonthlyRetrospective) -> RetrospectiveOut:
    completed_label, planned_label = scale_labels_for(item.year_month)
    return RetrospectiveOut(
        id=item.id,
        year_month=item.year_month,
        title=item.title,
        scale_sheet_url=item.scale_sheet_url or "",
        online_issues_url=item.online_issues_url or "",
        scale_completed=_parse_rows(item.scale_completed_json),
        scale_planned=_parse_rows(item.scale_planned_json),
        problems=_parse_strings(item.problems_json),
        todos=_parse_strings(item.todos_json),
        scale_completed_label=completed_label,
        scale_planned_label=planned_label,
        created_at=item.created_at,
        updated_at=item.updated_at,
    )


def apply_update(item: MonthlyRetrospective, data: dict[str, Any]) -> None:
    if "title" in data and data["title"] is not None:
        item.title = data["title"]
    if "scale_sheet_url" in data and data["scale_sheet_url"] is not None:
        item.scale_sheet_url = data["scale_sheet_url"]
    if "online_issues_url" in data and data["online_issues_url"] is not None:
        item.online_issues_url = data["online_issues_url"]
    if "scale_completed" in data and data["scale_completed"] is not None:
        item.scale_completed_json = dump_rows(data["scale_completed"])
    if "scale_planned" in data and data["scale_planned"] is not None:
        item.scale_planned_json = dump_rows(data["scale_planned"])
    if "problems" in data and data["problems"] is not None:
        item.problems_json = dump_strings(data["problems"])
    if "todos" in data and data["todos"] is not None:
        item.todos_json = dump_strings(data["todos"])
