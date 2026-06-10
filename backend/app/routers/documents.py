from typing import List

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.auth import get_current_user, get_edit_user
from app.database import get_db
from app.models import DocumentItem
from app.schemas import DocumentCreate, DocumentOut, DocumentUpdate

router = APIRouter(prefix="/api/documents", tags=["文档管理"])


@router.get("", response_model=List[DocumentOut])
def list_documents(
    keyword: str = Query(""),
    db: Session = Depends(get_db),
    _=Depends(get_current_user),
):
    q = db.query(DocumentItem)
    if keyword:
        q = q.filter(DocumentItem.name.contains(keyword))
    return q.order_by(DocumentItem.sort_order, DocumentItem.id).all()


@router.post("", response_model=DocumentOut)
def create_document(
    body: DocumentCreate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    item = DocumentItem(**body.model_dump())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.patch("/{item_id}", response_model=DocumentOut)
def update_document(
    item_id: int,
    body: DocumentUpdate,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    item = db.query(DocumentItem).filter(DocumentItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="文档不存在")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return item


@router.delete("/{item_id}")
def delete_document(
    item_id: int,
    db: Session = Depends(get_db),
    _=Depends(get_edit_user),
):
    item = db.query(DocumentItem).filter(DocumentItem.id == item_id).first()
    if not item:
        raise HTTPException(status_code=404, detail="文档不存在")
    db.delete(item)
    db.commit()
    return {"ok": True}
