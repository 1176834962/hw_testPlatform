"""可配置测试人员：从用户表读取，供看板、禅道统计、需求表单、企微提醒使用。"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, List, Optional

from sqlalchemy.orm import Session

from app.models import User

DEFAULT_CHART_COLORS = [
    "#2b6cb0",
    "#00a896",
    "#66bb6a",
    "#e6a23c",
    "#8b5cf6",
    "#f59e0b",
    "#ec4899",
    "#14b8a6",
]


@dataclass(frozen=True)
class TesterProfile:
    id: int
    label: str
    username: str
    aliases: tuple[str, ...]
    phone: str
    chart_color: str


def _split_aliases(raw: str) -> List[str]:
    if not raw:
        return []
    parts: List[str] = []
    for chunk in raw.replace("，", ",").split(","):
        name = chunk.strip()
        if name:
            parts.append(name)
    return parts


def tester_label(user: User) -> str:
    text = (user.tester_label or user.display_name or user.username or "").strip()
    return text


def aliases_for_user(user: User) -> List[str]:
    names = {tester_label(user).lower()}
    names.add((user.display_name or "").strip().lower())
    names.add((user.username or "").strip().lower())
    for item in _split_aliases(user.zentao_aliases or ""):
        names.add(item.lower())
    return [n for n in names if n]


def list_tester_profiles(db: Session) -> List[TesterProfile]:
    users = (
        db.query(User)
        .filter(User.is_active.is_(True), User.is_tester.is_(True))
        .order_by(User.id.asc())
        .all()
    )
    profiles: List[TesterProfile] = []
    for idx, user in enumerate(users):
        label = tester_label(user)
        if not label:
            continue
        color = (user.chart_color or "").strip() or DEFAULT_CHART_COLORS[
            idx % len(DEFAULT_CHART_COLORS)
        ]
        profiles.append(
            TesterProfile(
                id=user.id,
                label=label,
                username=user.username,
                aliases=tuple(aliases_for_user(user)),
                phone=(user.phone or "").strip(),
                chart_color=color,
            )
        )
    return profiles


def build_alias_lookup(profiles: List[TesterProfile]) -> Dict[str, str]:
    lookup: Dict[str, str] = {}
    for profile in profiles:
        for alias in profile.aliases:
            lookup[alias] = profile.label
    return lookup


def resolve_tester_label(label: str, lookup: Dict[str, str]) -> Optional[str]:
    if not label:
        return None
    return lookup.get(label.strip().lower())


def match_tester_label(label: str, tester_label_name: str, lookup: Dict[str, str]) -> bool:
    resolved = resolve_tester_label(label, lookup)
    return resolved == tester_label_name if resolved else False


def phone_map(profiles: List[TesterProfile]) -> Dict[str, str]:
    return {p.label: p.phone for p in profiles if p.phone}
