"""从需求名称解析禅道迭代代号，并匹配执行（迭代）。"""

from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

# 例：HW.202605.1-收益测算工具、HW.202603.3.J-用户端功能优化、HW.202603.6 -电池SOC
ITERATION_CODE_RE = re.compile(r"^([A-Z]{2,}\.\d{6}\.\d+(?:\.J)?)")


def parse_iteration_code(requirement_name: str) -> Optional[str]:
    """从需求名称提取迭代代号，如 HW.202605.1。"""
    if not requirement_name:
        return None
    m = ITERATION_CODE_RE.match(requirement_name.strip())
    return m.group(1) if m else None


def match_execution_by_code(
    executions: List[Dict[str, Any]], iteration_code: str
) -> Optional[Dict[str, Any]]:
    """在项目执行列表中按名称精确匹配迭代。"""
    code = iteration_code.strip()
    for item in executions:
        if (item.get("name") or "").strip() == code:
            return item
    return None
