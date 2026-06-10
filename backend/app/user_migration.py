"""用户表结构迁移（SQLite 增量加列）及测试人员默认数据。"""

from __future__ import annotations

from sqlalchemy import inspect, text

from app.config import settings
from app.database import engine
from app.models import User, UserRole
from app.role_labels import ADMIN_DISPLAY_NAME

# 测试人员预设：按显示名 / 中文用户名 / 禅道帐号匹配
_TESTER_PRESETS = {
    "郑志": {
        "label": "郑志",
        "aliases": "zhengzhi",
        "phone_env": "zhengzhi",
        "color": "#2b6cb0",
    },
    "史山来": {
        "label": "史山来",
        "aliases": "shishanlai",
        "phone_env": "shishanlai",
        "color": "#00a896",
    },
    "李杰": {
        "label": "李杰",
        "aliases": "lijie07,lijie",
        "phone_env": "lijie",
        "color": "#66bb6a",
    },
    "丘其超": {
        "label": "丘其超",
        "aliases": "qiuqichao",
        "phone_env": "qiuqichao",
        "color": "#e6a23c",
    },
    # 禅道 / 登录帐号
    "zhengzhi": {
        "label": "郑志",
        "aliases": "zhengzhi",
        "phone_env": "zhengzhi",
        "color": "#2b6cb0",
    },
    "shishanlai": {
        "label": "史山来",
        "aliases": "shishanlai",
        "phone_env": "shishanlai",
        "color": "#00a896",
    },
    "lijie07": {
        "label": "李杰",
        "aliases": "lijie07,lijie",
        "phone_env": "lijie",
        "color": "#66bb6a",
    },
    "lijie": {
        "label": "李杰",
        "aliases": "lijie07,lijie",
        "phone_env": "lijie",
        "color": "#66bb6a",
    },
    "qiuqichao": {
        "label": "丘其超",
        "aliases": "qiuqichao",
        "phone_env": "qiuqichao",
        "color": "#e6a23c",
    },
}


def migrate_user_tester_fields() -> None:
    insp = inspect(engine)
    if "users" not in insp.get_table_names():
        return
    cols = {c["name"] for c in insp.get_columns("users")}
    statements = []
    if "is_tester" not in cols:
        statements.append(
            "ALTER TABLE users ADD COLUMN is_tester BOOLEAN NOT NULL DEFAULT 0"
        )
    if "tester_label" not in cols:
        statements.append("ALTER TABLE users ADD COLUMN tester_label VARCHAR(64) DEFAULT ''")
    if "zentao_aliases" not in cols:
        statements.append(
            "ALTER TABLE users ADD COLUMN zentao_aliases VARCHAR(256) DEFAULT ''"
        )
    if "phone" not in cols:
        statements.append("ALTER TABLE users ADD COLUMN phone VARCHAR(32) DEFAULT ''")
    if "chart_color" not in cols:
        statements.append("ALTER TABLE users ADD COLUMN chart_color VARCHAR(32) DEFAULT ''")
    if not statements:
        return
    with engine.begin() as conn:
        for sql in statements:
            conn.execute(text(sql))


def _phone_by_env_key(key: str) -> str:
    mapping = {
        "zhengzhi": (settings.tester_phone_zhengzhi or "").strip(),
        "shishanlai": (settings.tester_phone_shishanlai or "").strip(),
        "lijie": (settings.tester_phone_lijie or "").strip(),
        "qiuqichao": (settings.tester_phone_qiuqichao or "").strip(),
    }
    return mapping.get(key, "")


def _preset_for_user(user: User) -> dict | None:
    for raw in (user.username, user.display_name, user.tester_label):
        if not raw:
            continue
        key = raw.strip()
        if key in _TESTER_PRESETS:
            return _TESTER_PRESETS[key]
        low = key.lower()
        if low in _TESTER_PRESETS:
            return _TESTER_PRESETS[low]
    if user.role == UserRole.admin:
        return _TESTER_PRESETS["史山来"]
    return None


def _apply_preset(user: User, preset: dict) -> None:
    user.is_tester = True
    user.tester_label = preset["label"]
    if not (user.zentao_aliases or "").strip():
        user.zentao_aliases = preset["aliases"]
    if not (user.chart_color or "").strip():
        user.chart_color = preset["color"]
    phone = _phone_by_env_key(preset["phone_env"])
    if phone and not (user.phone or "").strip():
        user.phone = phone


_USERNAME_TO_ENGLISH = {
    "郑志": "zhengzhi",
    "李杰": "lijie",
    "丘其超": "qiuqichao",
    "史山来": "shishanlai",
}


def migrate_usernames_to_lowercase(db) -> None:
    """将中文用户名改为英文小写；其余用户名统一为小写。"""
    users = db.query(User).all()
    used = {(u.username or "").strip().lower() for u in users}
    for user in users:
        raw = (user.username or "").strip()
        if not raw:
            continue
        target = _USERNAME_TO_ENGLISH.get(raw) or raw.lower()
        if target == raw:
            continue
        if target in used and target != raw.lower():
            continue
        used.discard(raw.lower())
        used.add(target)
        user.username = target
    db.commit()


def seed_tester_flags(db) -> None:
    """同步测试人员标记：郑志、史山来（管理员）、李杰、丘其超。"""
    users = db.query(User).all()
    for user in users:
        preset = _preset_for_user(user)
        if not preset:
            continue
        _apply_preset(user, preset)
        if user.role == UserRole.admin and user.display_name in (
            ADMIN_DISPLAY_NAME,
            "史山来",
            "",
        ):
            user.tester_label = "史山来"
            if not (user.zentao_aliases or "").strip():
                user.zentao_aliases = "shishanlai"
    db.commit()
