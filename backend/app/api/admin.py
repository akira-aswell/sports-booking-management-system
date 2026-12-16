from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.orm import Session
from app.core.security import require_roles
from app.db.session import get_db
from app.models import Booking, Court, Match, Payment, Tournament, User, UserRole
from app.schemas import AdminUserOut, UserActiveIn

router=APIRouter(prefix='/admin',tags=['Admin'])

@router.get('/overview')
def overview(db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.ADMIN))):
    return {
        'users':db.scalar(select(func.count()).select_from(User)) or 0,
        'courts':db.scalar(select(func.count()).select_from(Court)) or 0,
        'bookings':db.scalar(select(func.count()).select_from(Booking)) or 0,
        'confirmed_bookings':db.scalar(select(func.count()).select_from(Booking).where(Booking.status=='CONFIRMED')) or 0,
        'tournaments':db.scalar(select(func.count()).select_from(Tournament)) or 0,
        'matches':db.scalar(select(func.count()).select_from(Match)) or 0,
        'demo_paid_amount':str(db.scalar(select(func.coalesce(func.sum(Payment.amount),0)).where(Payment.status=='PAID')) or 0),
        'payment_note':'Chỉ là thanh toán mô phỏng, không phải doanh thu đã nhận.',
    }

@router.get('/users',response_model=list[AdminUserOut])
def users(db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.ADMIN))):
    return db.scalars(select(User).order_by(User.id.desc()).limit(200)).all()

@router.patch('/users/{user_id}/active',response_model=AdminUserOut)
def active(user_id:int,body:UserActiveIn,db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.ADMIN))):
    target=db.get(User,user_id)
    if not target: raise HTTPException(404,'Không tìm thấy người dùng')
    if target.id==user.id and not body.active: raise HTTPException(409,'Không thể tự khóa tài khoản Admin đang dùng')
    target.active=body.active
    db.commit();return target
