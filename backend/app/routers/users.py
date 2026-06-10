from typing import List

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.auth import get_admin_user, get_current_user, hash_password
from app.database import get_db
from app.models import User, UserRole
from app.schemas import TesterOut, UserCreate, UserOut, UserUpdate
from app.testers import list_tester_profiles, tester_label

router = APIRouter(prefix="/api/users", tags=["用户管理"])


def _apply_tester_fields(user: User, body) -> None:
    if getattr(body, "is_tester", None) is not None:
        user.is_tester = body.is_tester
    if getattr(body, "tester_label", None) is not None:
        user.tester_label = body.tester_label.strip()
    if getattr(body, "zentao_aliases", None) is not None:
        user.zentao_aliases = body.zentao_aliases.strip()
    if getattr(body, "phone", None) is not None:
        user.phone = body.phone.strip()
    if getattr(body, "chart_color", None) is not None:
        user.chart_color = body.chart_color.strip()


@router.get("/testers", response_model=List[TesterOut])
def list_testers(db: Session = Depends(get_db), _=Depends(get_current_user)):
    """可参与需求/看板统计的测试人员（已启用且勾选「测试人员」）。"""
    profiles = list_tester_profiles(db)
    return [
        TesterOut(
            id=p.id,
            label=p.label,
            username=p.username,
            zentao_aliases=",".join(
                a for a in p.aliases if a not in {p.label.lower(), p.username.lower()}
            ),
            phone=p.phone,
            chart_color=p.chart_color,
        )
        for p in profiles
    ]


@router.get("", response_model=List[UserOut])
def list_users(db: Session = Depends(get_db), _=Depends(get_admin_user)):
    return (
        db.query(User)
        .filter(User.role != UserRole.admin)
        .order_by(User.created_at.desc())
        .all()
    )


@router.post("", response_model=UserOut, status_code=status.HTTP_201_CREATED)
def create_user(body: UserCreate, db: Session = Depends(get_db), _=Depends(get_admin_user)):
    if db.query(User).filter(User.username == body.username).first():
        raise HTTPException(status_code=400, detail="用户名已存在")
    user = User(
        username=body.username,
        password_hash=hash_password(body.password),
        display_name=body.display_name or body.username,
        permission=body.permission,
        role=UserRole.employee,
        is_tester=body.is_tester,
        tester_label=body.tester_label.strip(),
        zentao_aliases=body.zentao_aliases.strip(),
        phone=body.phone.strip(),
        chart_color=body.chart_color.strip(),
    )
    if user.is_tester and not user.tester_label:
        user.tester_label = tester_label(user)
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


@router.patch("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    body: UserUpdate,
    db: Session = Depends(get_db),
    _=Depends(get_admin_user),
):
    user = db.query(User).filter(User.id == user_id, User.role != UserRole.admin).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    if body.display_name is not None:
        user.display_name = body.display_name
    if body.permission is not None:
        user.permission = body.permission
    if body.password is not None:
        user.password_hash = hash_password(body.password)
    if body.is_active is not None:
        user.is_active = body.is_active
    _apply_tester_fields(user, body)
    if user.is_tester and not (user.tester_label or "").strip():
        user.tester_label = tester_label(user)
    db.commit()
    db.refresh(user)
    return user


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(user_id: int, db: Session = Depends(get_db), _=Depends(get_admin_user)):
    user = db.query(User).filter(User.id == user_id, User.role != UserRole.admin).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    db.delete(user)
    db.commit()
