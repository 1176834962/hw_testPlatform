"""禅道迭代页面链接（只读解析，不修改禅道数据）。"""

from __future__ import annotations

from typing import Any, Dict, Optional

from app.config import settings
from app.zentao_cache import find_execution_by_code
from app.zentao_client import ZenTaoClient, ZenTaoError
from app.zentao_iteration import parse_iteration_code


def build_execution_url(
    base_url: str, execution_id: int, *, page: str = "task"
) -> str:
    """迭代 Web 页：execution-task / execution-bug。"""
    root = (base_url or settings.zentao_base_url or "").rstrip("/")
    slug = "execution-task" if page == "task" else "execution-bug"
    return f"{root}/{slug}-{int(execution_id)}.html"


def build_execution_bug_url(base_url: str, execution_id: int) -> str:
    return build_execution_url(base_url, execution_id, page="bug")


def resolve_requirement_zentao_link(
    client: Optional[ZenTaoClient],
    requirement_name: str,
    project_id: int,
    cache: Dict[str, Any],
) -> Dict[str, Any]:
    """
    从需求名称解析迭代代号并匹配禅道执行，返回可跳转 URL。
    cache 键：迭代代号 -> execution_id；未匹配记 None。
    """
    code = parse_iteration_code(requirement_name)
    empty: Dict[str, Any] = {
        "iteration_code": code,
        "zentao_execution_id": None,
        "zentao_url": None,
        "zentao_linked": False,
    }
    if not code or not client or not client.configured:
        return empty

    if code not in cache:
        try:
            execution = find_execution_by_code(client, project_id, code)
            cache[code] = int(execution["id"]) if execution else None
        except ZenTaoError:
            cache[code] = None

    execution_id = cache.get(code)
    if not execution_id:
        return empty

    return {
        "iteration_code": code,
        "zentao_execution_id": execution_id,
        "zentao_url": build_execution_url(client.base_url, execution_id, page="task"),
        "zentao_linked": True,
    }
