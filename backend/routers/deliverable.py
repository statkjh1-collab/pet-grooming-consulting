import base64
import binascii
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, Response
from sqlalchemy.orm import Session, undefer

from database import get_db
from models import Deliverable
from schemas import DeliverableCreate, DeliverableRead

router = APIRouter(prefix="/api/deliverables", tags=["deliverables"])

MAX_FILE_BYTES = 10 * 1024 * 1024  # 10MB


@router.get("", response_model=list[DeliverableRead])
def list_deliverables(category: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Deliverable)
    if category:
        query = query.filter(Deliverable.category == category)
    return query.order_by(Deliverable.date.desc(), Deliverable.id.desc()).all()


@router.post("", response_model=DeliverableRead, status_code=201)
def create_deliverable(payload: DeliverableCreate, db: Session = Depends(get_db)):
    data = payload.model_dump(exclude={"file_base64"})
    file_bytes = None
    if payload.file_base64:
        try:
            file_bytes = base64.b64decode(payload.file_base64, validate=True)
        except (binascii.Error, ValueError):
            raise HTTPException(status_code=400, detail="파일 데이터가 올바르지 않습니다")
        if len(file_bytes) > MAX_FILE_BYTES:
            raise HTTPException(status_code=413, detail="파일은 10MB까지 올릴 수 있습니다")
    item = Deliverable(**data, file_data=file_bytes, file_size=len(file_bytes) if file_bytes else 0)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


@router.get("/{deliverable_id}/file")
def download_deliverable(deliverable_id: int, db: Session = Depends(get_db)):
    item = (
        db.query(Deliverable)
        .options(undefer(Deliverable.file_data))
        .filter(Deliverable.id == deliverable_id)
        .first()
    )
    if item is None or not item.file_data:
        raise HTTPException(status_code=404, detail="파일을 찾을 수 없습니다")
    filename = item.file_name or f"deliverable-{item.id}"
    return Response(
        content=item.file_data,
        media_type=item.file_type or "application/octet-stream",
        headers={"Content-Disposition": f"attachment; filename*=UTF-8''{quote(filename)}"},
    )


@router.delete("/{deliverable_id}", status_code=204)
def delete_deliverable(deliverable_id: int, db: Session = Depends(get_db)):
    item = db.get(Deliverable, deliverable_id)
    if item is None:
        raise HTTPException(status_code=404, detail="산출물을 찾을 수 없습니다")
    db.delete(item)
    db.commit()
