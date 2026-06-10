"""数据看板 · 人员模块：按月份统计测试人员的任务数与 Bug 总数（不区分状态）。"""

from __future__ import annotations

import re
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime
from typing import Any, Dict, List, Optional

from app.testers import TesterProfile
from app.zentao_client import ZenTaoClient, ZenTaoError
from app.zentao_testers import resolve_dashboard_tester

_MONTH_RE = re.compile(r"^(\d{4})-(\d{2})")
_TASK_FETCH_WORKERS = 10


def _person_label(user_field: Any) -> str:
    if isinstance(user_field, dict):
        return (user_field.get("realname") or user_field.get("account") or "").strip()
    return str(user_field or "").strip()


def _parse_month(iso_value: Optional[str]) -> Optional[str]:
    if not iso_value:
        return None
    text = str(iso_value).strip()
    if len(text) >= 7:
        candidate = text[:7]
        if _MONTH_RE.match(candidate):
            return candidate
    try:
        normalized = text.replace("Z", "+00:00")
        dt = datetime.fromisoformat(normalized)
        return dt.strftime("%Y-%m")
    except ValueError:
        return None


def _task_consumed_hours(task: Dict[str, Any]) -> float:
    raw = task.get("consumed")
    if raw is None or raw == "":
        return 0.0
    try:
        return float(raw)
    except (TypeError, ValueError):
        return 0.0


def _task_completion_month(task: Dict[str, Any]) -> Optional[str]:
    for key in ("finishedDate", "closedDate"):
        month = _parse_month(task.get(key))
        if month:
            return month
    return None


def _month_label(month_key: str) -> str:
    m = _MONTH_RE.match(month_key)
    if not m:
        return month_key
    return f"{m.group(1)}年{int(m.group(2))}月"


def _list_execution_ids(client: ZenTaoClient, project_id: int) -> List[int]:
    ids: List[int] = []
    page = 1
    limit = 200
    while page <= 50:
        items = client.list_project_executions(
            project_id, limit=limit, page=page, status="all"
        )
        if not items:
            break
        for item in items:
            ids.append(int(item["id"]))
        if len(items) < limit:
            break
        page += 1
    return ids


def _fetch_execution_tasks(client: ZenTaoClient, execution_id: int) -> List[Dict[str, Any]]:
    return list(client.iter_execution_tasks(execution_id))


def _fetch_all_execution_tasks(
    client: ZenTaoClient, execution_ids: List[int]
) -> List[Dict[str, Any]]:
    if not execution_ids:
        return []
    workers = min(_TASK_FETCH_WORKERS, len(execution_ids))
    tasks: List[Dict[str, Any]] = []
    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = {
            pool.submit(_fetch_execution_tasks, client, eid): eid
            for eid in execution_ids
        }
        for future in as_completed(futures):
            tasks.extend(future.result())
    return tasks


def _empty_personnel(profiles: List[TesterProfile]) -> Dict[str, Any]:
    return {
        "zentao_linked": False,
        "months": [],
        "rows": [
            {
                "tester_name": p.label,
                "by_month": [],
                "tasks_total": 0,
                "bugs_total": 0,
                "consumed_total": 0,
            }
            for p in profiles
        ],
    }


def summarize_personnel_monthly(
    client: ZenTaoClient,
    project_id: int,
    profiles: List[TesterProfile],
    *,
    alias_lookup: Dict[str, str],
) -> Dict[str, Any]:
    labels = [p.label for p in profiles]
    empty = _empty_personnel(profiles)
    if not client or not client.configured or not labels:
        return empty

    stats: Dict[str, Dict[str, Dict[str, float]]] = {
        name: defaultdict(lambda: {"tasks": 0, "bugs": 0, "consumed": 0.0})
        for name in labels
    }
    month_set: set[str] = set()

    try:
        client.open_session()
        client.ensure_token()
        for bug in client.iter_project_bugs(project_id, status="all"):
            month = _parse_month(bug.get("openedDate"))
            if not month:
                continue
            creator = _person_label(bug.get("openedBy"))
            tester = resolve_dashboard_tester(creator, alias_lookup)
            if tester:
                stats[tester][month]["bugs"] += 1
                month_set.add(month)

        execution_ids = _list_execution_ids(client, project_id)
        for task in _fetch_all_execution_tasks(client, execution_ids):
            month = _task_completion_month(task)
            if not month:
                continue
            assignee = _person_label(task.get("assignedTo"))
            tester = resolve_dashboard_tester(assignee, alias_lookup)
            if tester:
                consumed = _task_consumed_hours(task)
                stats[tester][month]["tasks"] += 1
                stats[tester][month]["consumed"] += consumed
                month_set.add(month)
    except ZenTaoError:
        return empty

    months = sorted(month_set, reverse=True)
    rows = []
    for tester in labels:
        by_month = []
        tasks_total = 0
        bugs_total = 0
        consumed_total = 0.0
        for month in months:
            cell = stats[tester].get(month, {"tasks": 0, "bugs": 0, "consumed": 0.0})
            tasks = int(cell["tasks"])
            bugs = int(cell["bugs"])
            consumed = float(cell["consumed"])
            tasks_total += tasks
            bugs_total += bugs
            consumed_total += consumed
            by_month.append(
                {
                    "month": month,
                    "month_label": _month_label(month),
                    "tasks": tasks,
                    "bugs_total": bugs,
                    "consumed": round(consumed, 2),
                }
            )
        rows.append(
            {
                "tester_name": tester,
                "by_month": by_month,
                "tasks_total": tasks_total,
                "bugs_total": bugs_total,
                "consumed_total": round(consumed_total, 2),
            }
        )

    return {
        "zentao_linked": True,
        "months": months,
        "rows": rows,
    }
