from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_edit_user
from app.database import get_db
from app.models import EnvType, PlatformAccount, PlatformType, RegionType
from app.schemas import PlatformAccountCreate, PlatformAccountOut, PlatformAccountUpdate

router = APIRouter(prefix="/api/platforms", tags=["平台链接与帐号"])


@router.get("", response_model=List[PlatformAccountOut])
def list_platforms(
    env: Optional[EnvType] = Query(None),
    region: Optional[RegionType] = Query(None),
    platform: Optional[PlatformType] = Query(None),
    keyword: str = Query(""),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = db.query(PlatformAccount)
    if env:
        q = q.filter(PlatformAccount.env == env)
    if region:
        q = q.filter(PlatformAccount.region == region)
    if platform:
        q = q.filter(PlatformAccount.platform == platform)
    if keyword:
        q = q.filter(
            or_(
                PlatformAccount.username.contains(keyword),
                PlatformAccount.url.contains(keyword),
                PlatformAccount.remark.contains(keyword),
            )
        )
    return q.order_by(
        PlatformAccount.env,
        PlatformAccount.region,
        PlatformAccount.platform,
        PlatformAccount.sort_order,
        PlatformAccount.id,
    ).all()


@router.post("", response_model=PlatformAccountOut)
def create_platform(
    body: PlatformAccountCreate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    data = body.model_dump()
    if data["env"] != EnvType.online:
        data["region"] = RegionType.none
    item = PlatformAccount(**data)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/{item_id}", response_model=PlatformAccountOut)
def update_platform(
    item_id: int,
    body: PlatformAccountUpdate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    item = db.query(PlatformAccount).filter(PlatformAccount.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="记录不存在")
    data = body.model_dump(exclude_unset=True)
    env = data.get("env", item.env)
    if env != EnvType.online:
        data["region"] = RegionType.none
    for k, v in data.items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}")
def delete_platform(
    item_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    item = db.query(PlatformAccount).filter(PlatformAccount.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="记录不存在")
    db.delete(item)
    db.commit()
    return {"ok": True}
