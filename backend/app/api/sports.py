from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.security import require_roles
from app.db.session import get_db
from app.models import Court, Sport, Tournament, UserRole
from app.schemas import SportIn, SportOut, SportPatch

router = APIRouter(prefix="/sports", tags=["Sports"])


@router.get("", response_model=list[SportOut])
def list_sports(db: Session = Depends(get_db)):
    return db.scalars(select(Sport).where(Sport.active.is_(True)).order_by(Sport.name)).all()


@router.get("/admin", response_model=list[SportOut])
def list_all_sports(
    db: Session = Depends(get_db),
    _admin=Depends(require_roles(UserRole.ADMIN)),
):
    return db.scalars(select(Sport).order_by(Sport.name)).all()


@router.post("", response_model=SportOut, status_code=201)
def create_sport(body: SportIn, db: Session = Depends(get_db), _admin=Depends(require_roles(UserRole.ADMIN))):
    sport = Sport(name=body.name, active=body.active)
    db.add(sport)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=409, detail="Môn thể thao đã tồn tại") from exc
    db.refresh(sport)
    return sport


@router.patch("/{sport_id}", response_model=SportOut)
def update_sport(sport_id: int, body: SportPatch, db: Session = Depends(get_db), _admin=Depends(require_roles(UserRole.ADMIN))):
    sport = db.get(Sport, sport_id)
    if not sport:
        raise HTTPException(404, "Không tìm thấy môn thể thao")
    for k, v in body.model_dump(exclude_unset=True).items():
        if v is None:
            raise HTTPException(422, "Trường cập nhật không thể null")
        setattr(sport, k, v)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, "Tên môn thể thao bị trùng") from exc
    db.refresh(sport)
    return sport


@router.delete("/{sport_id}", status_code=204)
def delete_sport(sport_id: int, db: Session = Depends(get_db), _admin=Depends(require_roles(UserRole.ADMIN))):
    sport = db.scalar(select(Sport).where(Sport.id == sport_id).with_for_update())
    if sport is None:
        raise HTTPException(404, "Không tìm thấy môn thể thao")
    conflict = "Môn thể thao đang được sử dụng. Vui lòng khóa môn thay vì xóa."
    for model in (Court, Tournament):
        if db.scalar(select(model.id).where(model.sport_id == sport_id).limit(1)) is not None:
            raise HTTPException(409, conflict)
    try:
        db.delete(sport)
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(409, conflict) from exc
