"""禅道执行维度统计（只读）：Bug 按创建者。"""

from __future__ import annotations

from typing import Any, Dict, Iterable, List, Optional

from app.zentao_cache import find_execution_by_code, get_cached_bug_stats
from app.zentao_client import ZenTaoClient, ZenTaoError
from app.zentao_iteration import parse_iteration_code
from app.zentao_testers import match_tester

_BUG_STATUS_CLOSED = "closed"
_BUG_STATUS_RESOLVED = "resolved"
_BUG_STATUS_UNCLOSED = "active"


def split_testers(testers: str) -> List[str]:
    if not testers:
        return []
    parts: List[str] = []
    for chunk in testers.replace("，", ",").split(","):
        name = chunk.strip()
        if name:
            parts.append(name)
    return parts


def _bug_creator_label(bug: Dict[str, Any]) -> str:
    opened = bug.get("openedBy")
    if isinstance(opened, dict):
        return (opened.get("realname") or opened.get("account") or "").strip()
    return str(opened or "").strip()


def _bug_status(bug: Dict[str, Any]) -> str:
    return (bug.get("status") or "").strip().lower()


def _iter_execution_bugs_all(
    client: ZenTaoClient, execution_id: int
) -> Iterable[Dict[str, Any]]:
    page = 1
    limit = 200
    while page <= 50:
        res = client.get_execution_bugs(
            execution_id, status="all", page=page, limit=limit
        )
        bugs = res.get("bugs") if isinstance(res, dict) else None
        if not bugs:
            break
        for bug in bugs:
            yield bug
        if len(bugs) < limit:
            break
        page += 1


def summarize_execution_for_testers(
    client: ZenTaoClient,
    execution_id: int,
    testers: List[str],
    alias_lookup: Dict[str, str],
) -> Dict[str, Any]:
    tester_list = testers or []
    person: Dict[str, Dict[str, int]] = {
        t: {"bugs_unclosed": 0, "bugs_resolved": 0, "bugs_closed": 0}
        for t in tester_list
    }
    bugs_unclosed = 0
    bugs_resolved = 0
    bugs_closed = 0

    for bug in _iter_execution_bugs_all(client, execution_id):
        status = _bug_status(bug)
        creator = _bug_creator_label(bug)
        if status == _BUG_STATUS_UNCLOSED:
            bugs_unclosed += 1
            bucket = "bugs_unclosed"
        elif status == _BUG_STATUS_RESOLVED:
            bugs_resolved += 1
            bucket = "bugs_resolved"
        elif status == _BUG_STATUS_CLOSED:
            bugs_closed += 1
            bucket = "bugs_closed"
        else:
            continue
        for tester in tester_list:
            if match_tester(creator, tester, alias_lookup):
                person[tester][bucket] += 1

    return {
        "bugs_unclosed": bugs_unclosed,
        "bugs_resolved": bugs_resolved,
        "bugs_closed": bugs_closed,
        "by_tester": person,
    }


def enrich_requirement_zentao(
    client: Optional[ZenTaoClient],
    requirement_name: str,
    testers: str,
    project_id: int,
    cache: Dict[str, Any],
    *,
    alias_lookup: Dict[str, str],
) -> Dict[str, Any]:
    empty = {
        "iteration_code": parse_iteration_code(requirement_name),
        "zentao_linked": False,
        "bugs_unclosed": None,
        "bugs_resolved": None,
        "bugs_closed": None,
        "by_tester": [],
    }
    if not client or not client.configured:
        return empty

    code = empty["iteration_code"]
    if not code:
        return empty

    cache_key = code
    if cache_key not in cache:
        try:
            execution = find_execution_by_code(client, project_id, code)
            cache[cache_key] = int(execution["id"]) if execution else None
        except ZenTaoError:
            cache[cache_key] = None

    execution_id = cache.get(cache_key)
    if not execution_id:
        return empty

    tester_list = split_testers(testers)
    stats_key = f"{execution_id}:{','.join(tester_list)}"

    def compute_stats() -> Dict[str, Any]:
        return summarize_execution_for_testers(
            client, execution_id, tester_list, alias_lookup
        )

    if stats_key not in cache:
        try:
            cache[stats_key] = get_cached_bug_stats(stats_key, compute_stats)
        except ZenTaoError:
            cache[stats_key] = None

    stats = cache.get(stats_key)
    if not stats:
        return {**empty, "zentao_linked": True, "iteration_code": code}

    by_tester = [
        {
            "tester_name": name,
            "bugs_unclosed": vals["bugs_unclosed"],
            "bugs_resolved": vals["bugs_resolved"],
            "bugs_closed": vals["bugs_closed"],
        }
        for name, vals in stats["by_tester"].items()
    ]
    return {
        "iteration_code": code,
        "zentao_linked": True,
        "bugs_unclosed": stats["bugs_unclosed"],
        "bugs_resolved": stats["bugs_resolved"],
        "bugs_closed": stats["bugs_closed"],
        "by_tester": by_tester,
    }
