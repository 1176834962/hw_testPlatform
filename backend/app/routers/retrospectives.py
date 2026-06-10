from typing import List

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_edit_user
from app.database import get_db
from app.models import MonthlyRetrospective
from app.retrospective_scale import fetch_scale_rows
from app.retrospective_utils import apply_update, to_retrospective_out
from app.seed_retrospective import ONLINE_ISSUES_URL, SCALE_SHEET_URL
from app.schemas import (
    RetrospectiveCreate,
    RetrospectiveOut,
    RetrospectiveSummaryOut,
    RetrospectiveProblemsUpdate,
    RetrospectiveTodosUpdate,
    RetrospectiveUpdate,
)

router = APIRouter(prefix="/api/retrospectives", tags=["月度复盘"])


@router.get("", response_model=List[RetrospectiveSummaryOut])
def list_retrospectives(
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    return (
        db.query(MonthlyRetrospective)
        .order_by(MonthlyRetrospective.year_month.desc())
        .all()
    )


@router.get("/{year_month}", response_model=RetrospectiveOut)
def get_retrospective(
    year_month: str,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    item = (
        db.query(MonthlyRetrospective)
        .filter(MonthlyRetrospective.year_month == year_month)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="该月份复盘不存在")
    return to_retrospective_out(item)


@router.post("", response_model=RetrospectiveOut)
def create_retrospective(
    body: RetrospectiveCreate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    exists = (
        db.query(MonthlyRetrospective)
        .filter(MonthlyRetrospective.year_month == body.year_month)
        .first()
    )
    if exists:
        raise HTTPException(status_code=400, detail="该月份复盘已存在")
    title = body.title.strip() or f"{body.year_month.replace('-', '')}复盘会"
    scale_completed, scale_planned = fetch_scale_rows(body.year_month, db)
    payload = body.model_dump()
    payload["scale_completed"] = scale_completed
    payload["scale_planned"] = scale_planned
    if not (body.scale_sheet_url or "").strip():
        payload["scale_sheet_url"] = SCALE_SHEET_URL
    if not (body.online_issues_url or "").strip():
        payload["online_issues_url"] = ONLINE_ISSUES_URL
    item = MonthlyRetrospective(
        year_month=body.year_month,
        title=title,
        scale_sheet_url=payload["scale_sheet_url"],
        online_issues_url=payload["online_issues_url"],
    )
    apply_update(item, payload)
    db.add(item)
    db.commit()
    db.refresh(item)
    return to_retrospective_out(item)


@router.patch("/{year_month}/problems", response_model=RetrospectiveOut)
def update_retrospective_problems(
    year_month: str,
    body: RetrospectiveProblemsUpdate,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """会议中记录遇到的问题，所有登录用户均可更新。"""
    item = (
        db.query(MonthlyRetrospective)
        .filter(MonthlyRetrospective.year_month == year_month)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="该月份复盘不存在")
    apply_update(item, {"problems": body.problems})
    db.commit()
    db.refresh(item)
    return to_retrospective_out(item)


@router.patch("/{year_month}/todos", response_model=RetrospectiveOut)
def update_retrospective_todos(
    year_month: str,
    body: RetrospectiveTodosUpdate,
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    """会议中记录 TODO，所有登录用户均可更新。"""
    item = (
        db.query(MonthlyRetrospective)
        .filter(MonthlyRetrospective.year_month == year_month)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="该月份复盘不存在")
    apply_update(item, {"todos": body.todos})
    db.commit()
    db.refresh(item)
    return to_retrospective_out(item)


@router.patch("/{year_month}", response_model=RetrospectiveOut)
def update_retrospective(
    year_month: str,
    body: RetrospectiveUpdate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    item = (
        db.query(MonthlyRetrospective)
        .filter(MonthlyRetrospective.year_month == year_month)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="该月份复盘不存在")
    apply_update(item, body.model_dump(exclude_unset=True))
    db.commit()
    db.refresh(item)
    return to_retrospective_out(item)


@router.delete("/{year_month}")
def delete_retrospective(
    year_month: str,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    item = (
        db.query(MonthlyRetrospective)
        .filter(MonthlyRetrospective.year_month == year_month)
        .first()
    )
    if not item:
        raise HTTPException(status_code=404, detail="该月份复盘不存在")
    db.delete(item)
    db.commit()
    return {"ok": True}
