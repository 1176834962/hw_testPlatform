"""禅道人员匹配（基于数据库可配置测试人员）。"""

from __future__ import annotations

from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.testers import (
    TesterProfile,
    build_alias_lookup,
    list_tester_profiles,
    match_tester_label,
    resolve_tester_label,
)


def get_tester_profiles(db: Session) -> List[TesterProfile]:
    return list_tester_profiles(db)


def get_tester_labels(db: Session) -> List[str]:
    return [p.label for p in list_tester_profiles(db)]


def get_alias_lookup(db: Session) -> Dict[str, str]:
    return build_alias_lookup(list_tester_profiles(db))


def resolve_dashboard_tester(label: str, lookup: Dict[str, str]) -> Optional[str]:
    return resolve_tester_label(label, lookup)


def match_tester(label: str, tester: str, lookup: Dict[str, str]) -> bool:
    return match_tester_label(label, tester, lookup)
