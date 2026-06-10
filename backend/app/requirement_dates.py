"""测试完成时间与上线时间互补：缺一则用另一项补齐。"""

from datetime import date
from typing import Optional, Tuple

from sqlalchemy.orm import Session

from app.models import Requirement


def align_test_complete_and_online(
    test_complete_time: Optional[date],
    online_time: Optional[date],
) -> Tuple[Optional[date], Optional[date]]:
    """缺一则互补；两者都有但不一致时以上线时间为准保持一致。"""
    if online_time and test_complete_time:
        if test_complete_time != online_time:
            return online_time, online_time
        return test_complete_time, online_time
    if online_time:
        return online_time, online_time
    if test_complete_time:
        return test_complete_time, test_complete_time
    return None, None


def apply_align_to_requirement(req: Requirement) -> None:
    complete, online = align_test_complete_and_online(req.test_complete_time, req.online_time)
    req.test_complete_time = complete
    req.online_time = online


def sync_all_requirement_dates(db: Session) -> int:
    """补齐库内所有需求的测试完成/上线时间，返回更新条数。"""
    updated = 0
    for req in db.query(Requirement).all():
        before = (req.test_complete_time, req.online_time)
        apply_align_to_requirement(req)
        if (req.test_complete_time, req.online_time) != before:
            updated += 1
    if updated:
        db.commit()
    return updated
