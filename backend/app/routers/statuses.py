from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_admin_user, get_current_user
from app.database import get_db
from app.models import ProgressStatus
from app.schemas import ProgressStatusBase, ProgressStatusOut

router = APIRouter(prefix="/api/statuses", tags=["版本进度配置"])


@router.get("", response_model=List[ProgressStatusOut])
def list_statuses(db: Session = Depends(get_db), _=Depends(get_current_user)):
    return db.query(ProgressStatus).order_by(ProgressStatus.sort_order, ProgressStatus.id).all()


@router.get("/public", response_model=List[ProgressStatusOut])
def list_statuses_public(db: Session = Depends(get_db)):
    return db.query(ProgressStatus).order_by(ProgressStatus.sort_order, ProgressStatus.id).all()


@router.post("", response_model=ProgressStatusOut, status_code=status.HTTP_201_CREATED)
def create_status(
    body: ProgressStatusBase,
    db: Session = Depends(get_db),
    _=Depends(get_admin_user),
):
    if db.query(ProgressStatus).filter(ProgressStatus.name == body.name).first():
        raise HTTPException(status_code=400, detail="状态名称已存在")
    s = ProgressStatus(**body.model_dump())
    db.add(s)
    db.commit()
    db.refresh(s)
    return s


@router.delete("/{status_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_status(
    status_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_admin_user),
):
    s = db.query(ProgressStatus).filter(ProgressStatus.id == status_id).first()
    if not s:
        raise HTTPException(status_code=404, detail="状态不存在")
    db.delete(s)
    db.commit()
