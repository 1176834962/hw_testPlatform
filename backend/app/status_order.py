"""版本进度：仅保留业务约定的 7 种状态及排序、颜色"""

from typing import Dict

from sqlalchemy import case
from sqlalchemy.orm import Session

from app.models import ProgressStatus, Requirement

# 列表顺序：一轮评审 → … → 延期
PROGRESS_STATUS_SORT: Dict[str, int] = {
    "一轮评审": 10,
    "二轮评审": 20,
    "待提测": 30,
    "测试中": 40,
    "验收中": 50,
    "测试完毕": 60,
    "延期": 90,
}

DEFAULT_STATUS_COLORS: Dict[str, str] = {
    "一轮评审": "#909399",
    "二轮评审": "#909399",
    "待提测": "#64748b",
    "测试中": "#2b6cb0",
    "验收中": "#00a896",
    "测试完毕": "#66bb6a",
    "延期": "#dc2626",
}

# 历史状态名称 → 新状态
LEGACY_STATUS_MAP: Dict[str, str] = {
    "待评审": "一轮评审",
    "用例评审中": "二轮评审",
    "冒烟通过": "验收中",
    "测试完成": "测试完毕",
    "已上线": "测试完毕",
}


def migrate_and_sync_progress_statuses(db: Session) -> None:
    """创建/校正 7 种进度，迁移旧数据，删除废弃状态。"""
    for name, sort_order in PROGRESS_STATUS_SORT.items():
        color = DEFAULT_STATUS_COLORS[name]
        row = db.query(ProgressStatus).filter(ProgressStatus.name == name).first()
        if row:
            row.sort_order = sort_order
            row.color = color
        else:
            db.add(ProgressStatus(name=name, sort_order=sort_order, color=color))
    db.flush()

    name_to_id = {s.name: s.id for s in db.query(ProgressStatus).all()}

    for req in db.query(Requirement).all():
        if not req.progress_status_id:
            continue
        old = db.query(ProgressStatus).filter(ProgressStatus.id == req.progress_status_id).first()
        if not old:
            continue
        if old.name in PROGRESS_STATUS_SORT:
            continue
        new_name = LEGACY_STATUS_MAP.get(old.name, "一轮评审")
        req.progress_status_id = name_to_id[new_name]

    canonical = set(PROGRESS_STATUS_SORT.keys())
    for status in db.query(ProgressStatus).all():
        if status.name not in canonical:
            db.delete(status)

    db.commit()


def sync_progress_status_sort(db: Session) -> None:
    migrate_and_sync_progress_statuses(db)


def order_requirements_by_workflow(query):
    """需求列表：按上线时间倒序，无上线时间的排在最后。"""
    nulls_last = case((Requirement.online_time.is_(None), 1), else_=0)
    return query.order_by(nulls_last, Requirement.online_time.desc(), Requirement.id.desc())
