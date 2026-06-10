"""禅道只读数据进程内 TTL 缓存，减少重复 HTTP。"""

from __future__ import annotations

import time
from typing import Any, Callable, Dict, Optional, Tuple

from app.zentao_client import ZenTaoClient
from app.zentao_iteration import match_execution_by_code

_EXECUTION_INDEX_TTL = 600
_STATS_TTL = 300
_UNCLOSED_COUNT_TTL = 120

_execution_index: Dict[str, Tuple[float, Dict[str, Dict[str, Any]]]] = {}
_bug_stats: Dict[str, Tuple[float, Dict[str, Any]]] = {}
_unclosed_counts: Dict[str, Tuple[float, int]] = {}


def _now() -> float:
    return time.time()


def get_execution_index(
    client: ZenTaoClient, project_id: int, *, force: bool = False
) -> Dict[str, Dict[str, Any]]:
    """项目下全部迭代 name -> execution，TTL 10 分钟。"""
    key = f"exec:{project_id}"
    if not force:
        cached = _execution_index.get(key)
        if cached and _now() - cached[0] < _EXECUTION_INDEX_TTL:
            return cached[1]

    index: Dict[str, Dict[str, Any]] = {}
    page = 1
    limit = 200
    while page <= 50:
        items = client.list_project_executions(
            project_id, limit=limit, page=page, status="all"
        )
        if not items:
            break
        for item in items:
            name = (item.get("name") or "").strip()
            if name:
                index[name] = item
        if len(items) < limit:
            break
        page += 1

    _execution_index[key] = (_now(), index)
    return index


def find_execution_by_code(
    client: ZenTaoClient, project_id: int, iteration_code: str
) -> Optional[Dict[str, Any]]:
    code = (iteration_code or "").strip()
    if not code:
        return None
    index = get_execution_index(client, project_id)
    hit = index.get(code)
    if hit:
        return hit
    return match_execution_by_code(list(index.values()), code)


def get_cached_bug_stats(
    cache_key: str,
    compute: Callable[[], Dict[str, Any]],
    *,
    ttl: int = _STATS_TTL,
) -> Dict[str, Any]:
    cached = _bug_stats.get(cache_key)
    if cached and _now() - cached[0] < ttl:
        return cached[1]
    data = compute()
    _bug_stats[cache_key] = (_now(), data)
    return data


def get_cached_unclosed_count(
    client: ZenTaoClient, execution_id: int
) -> int:
    key = f"unclosed:{execution_id}"
    cached = _unclosed_counts.get(key)
    if cached and _now() - cached[0] < _UNCLOSED_COUNT_TTL:
        return cached[1]

    res = client.get_execution_bugs(
        execution_id, status="unresolved", page=1, limit=1
    )
    if isinstance(res, dict) and "total" in res:
        count = int(res["total"] or 0)
    else:
        count = client._count_execution_bugs_unclosed_paginated(execution_id)

    _unclosed_counts[key] = (_now(), count)
    return count


def invalidate_all() -> None:
    _execution_index.clear()
    _bug_stats.clear()
    _unclosed_counts.clear()
