"""中国节假日判断：通过 timor.tech 免费 API 判断某日是否为工作日（含补班识别）。"""

from __future__ import annotations

from datetime import date, datetime
from typing import Optional

import httpx

_HOLIDAY_API = "https://timor.tech/api/holiday/info"


def _parse_date(d: str) -> Optional[date]:
    for fmt in ("%Y-%m-%d", "%Y%m%d"):
        try:
            return datetime.strptime(d, fmt).date()
        except ValueError:
            continue
    return None


def is_chinese_workday(check_date: Optional[str | date] = None) -> bool:
    """
    判断指定日期是否为中国工作日。

    - 正常周一~周五 → True
    - 法定节假日（含调休放假）→ False
    - 周末补班日 → True
    - API 不可用时回退为简单周末判断

    Args:
        check_date: 日期字符串 (YYYY-MM-DD) 或 date 对象，默认今天。
    """
    if check_date is None:
        dt = date.today()
    elif isinstance(check_date, date):
        dt = check_date
    else:
        parsed = _parse_date(check_date)
        if parsed is None:
            raise ValueError(f"无法解析日期: {check_date}")
        dt = parsed

    date_str = dt.strftime("%Y-%m-%d")
    url = f"{_HOLIDAY_API}/{date_str}"

    try:
        response = httpx.get(url, timeout=10.0)
        response.raise_for_status()
        data = response.json()
    except Exception:
        # API 不可用，回退为简单周末判断
        return dt.weekday() < 5

    if data.get("code") != 0:
        return dt.weekday() < 5

    # type.type: 0=工作日(含补班), 1=休息日(周末/节假日), 2=节假日
    type_info = data.get("type", {})
    return type_info.get("type") == 0


def get_holiday_info(check_date: Optional[str | date] = None) -> dict:
    """
    获取指定日期的节假日详细信息，用于日志/调试。
    返回 dict 包含 is_workday, type_name, holiday_name 等字段。
    """
    if check_date is None:
        dt = date.today()
    elif isinstance(check_date, date):
        dt = check_date
    else:
        parsed = _parse_date(check_date)
        if parsed is None:
            raise ValueError(f"无法解析日期: {check_date}")
        dt = parsed

    date_str = dt.strftime("%Y-%m-%d")
    url = f"{_HOLIDAY_API}/{date_str}"

    try:
        response = httpx.get(url, timeout=10.0)
        response.raise_for_status()
        data = response.json()
    except Exception:
        wd = dt.weekday() < 5
        return {
            "is_workday": wd,
            "date": date_str,
            "type_name": "工作日" if wd else "周末",
            "holiday_name": None,
            "api_available": False,
        }

    if data.get("code") != 0:
        wd = dt.weekday() < 5
        return {
            "is_workday": wd,
            "date": date_str,
            "type_name": "工作日" if wd else "周末",
            "holiday_name": None,
            "api_available": False,
        }

    type_info = data.get("type", {})
    holiday_info = data.get("holiday") or {}
    is_wd = type_info.get("type") == 0

    return {
        "is_workday": is_wd,
        "date": date_str,
        "type_name": type_info.get("name", ""),
        "week": type_info.get("week", -1),
        "holiday_name": holiday_info.get("name"),
        "api_available": True,
    }
