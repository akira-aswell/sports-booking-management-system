from datetime import timedelta, datetime, timezone
from typing import Literal

from sqlalchemy import and_, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload
from fastapi import APIRouter, Depends, HTTPException, Query

from app.core.security import get_current_user, require_roles
from app.db.session import get_db
from app.models import Booking, Payment, CourtAllocation, Court, Sport, User, UserRole
from app.schemas import BookingIn, BookingOut, RescheduleIn, PaymentSubmitIn
from app.api.courts import SPORT_SUSPENDED
from app.services.payments import transfer_reference
from app.services.scheduling import check_interval, fee, notify, conflict_from_db, utc, lock_court

router = APIRouter(prefix='/bookings', tags=['Bookings'])


def enrich(b: Booking):
    pay = b.payment
    return BookingOut.model_validate({
        'id': b.id, 'court_id': b.court_id, 'player_id': b.player_id,
        'start_at': utc(b.start_at), 'end_at': utc(b.end_at), 'status': b.status,
        'total_amount': b.total_amount, 'note': b.note, 'created_at': utc(b.created_at),
        'court_name': b.court.name, 'player_name': b.player.full_name,
        'payment_status': pay.status if pay else 'UNPAID',
        'payment_reference': (pay.reference or transfer_reference(b.id)) if pay else '',
    })


def booking_query():
    return select(Booking).options(selectinload(Booking.court), selectinload(Booking.player),
                                   selectinload(Booking.payment))


def access_booking(db: Session, booking_id: int, user: User, *, for_update: bool = False):
    if for_update:
        db.execute(select(Booking.id).where(Booking.id==booking_id).with_for_update()).scalar_one_or_none()
    b = db.scalar(booking_query().where(Booking.id == booking_id))
    if b is None:
        raise HTTPException(404,'Không tìm thấy đơn đặt sân')
    if user.role != UserRole.ADMIN and user.id not in (b.player_id, b.court.owner_id):
        raise HTTPException(403,'Bạn không có quyền xem đơn này')
    return b


def owner_scope(query, user: User):
    if user.role not in (UserRole.OWNER, UserRole.ADMIN):
        raise HTTPException(403, 'Chỉ chủ sân xem được danh sách đặt sân')
    if user.role == UserRole.OWNER:
        query = query.join(Court, Booking.court_id == Court.id).where(Court.owner_id == user.id)
    return query


TAB_FILTERS = {
    status: Booking.status == status for status in ("PENDING", "CONFIRMED", "CANCELLED", "REJECTED")
}
TAB_FILTERS["SUBMITTED"] = and_(Booking.status == "CONFIRMED", Payment.status == "SUBMITTED")


@router.get('/owner-counts')
def owner_counts(db: Session = Depends(get_db), user: User = Depends(get_current_user)) -> dict[str, int]:
    query = select(
        func.count().label("ALL"),
        *(func.count().filter(predicate).label(tab) for tab, predicate in TAB_FILTERS.items()),
    ).select_from(Booking).outerjoin(Booking.payment)
    return dict(db.execute(owner_scope(query, user)).mappings().one())


@router.get('', response_model=list[BookingOut])
def list_bookings(
    scope: Literal["mine", "owner", "all"] = "mine",
    tab: Literal["ALL", "PENDING", "CONFIRMED", "SUBMITTED", "CANCELLED", "REJECTED"] = "ALL",
    sort: Literal["start_asc", "start_desc", "created_asc", "created_desc"] = "start_desc",
    limit: int = Query(200, ge=1, le=200), offset: int = Query(0, ge=0),
    db: Session = Depends(get_db), user: User = Depends(get_current_user),
):
    query = booking_query()
    if scope == "owner":
        query = owner_scope(query, user)
    elif scope == "all":
        if user.role != UserRole.ADMIN:
            raise HTTPException(403, 'Chỉ Admin xem tất cả đơn đặt')
    else:
        query = query.where(Booking.player_id == user.id)
    if tab == "SUBMITTED":
        query = query.join(Booking.payment)
    if tab != "ALL":
        query = query.where(TAB_FILTERS[tab])
    column = Booking.start_at if sort.startswith("start") else Booking.created_at
    order = (column, Booking.id) if sort.endswith("asc") else (column.desc(), Booking.id.desc())
    return [enrich(b) for b in db.scalars(query.order_by(*order).offset(offset).limit(limit))]


@router.post('', response_model=BookingOut, status_code=201)
def create_booking(body:BookingIn, db:Session=Depends(get_db), user:User=Depends(require_roles(UserRole.PLAYER, UserRole.ADMIN))):
    lock_court(db, body.court_id)
    court = db.get(Court, body.court_id)
    if not court:
        raise HTTPException(404, 'Không tìm thấy sân')
    # Serialize creation with an admin lock, without blocking bookings on other courts.
    sport = db.scalar(select(Sport).where(Sport.id == court.sport_id).with_for_update(read=True))
    if not sport or not sport.active:
        raise HTTPException(409, SPORT_SUSPENDED)
    start,end = check_interval(db,court,body.start_at,body.end_at)
    cost=fee(court,start,end)
    try:
        b=Booking(court_id=court.id,player_id=user.id,start_at=start,end_at=end,total_amount=cost,note=body.note,status='PENDING')
        db.add(b)
        db.flush()
        db.add(CourtAllocation(court_id=court.id,booking_id=b.id,start_at=start,end_at=end+timedelta(minutes=court.buffer_minutes),active=True))
        reference = transfer_reference(b.id, sport.name, court.district, user.full_name)
        db.add(Payment(booking_id=b.id, amount=cost, status='UNPAID',
                       method='DEMO_TRANSFER', reference=reference))
        notify(db,court.owner_id,'Đơn đặt sân mới',f'{user.full_name} muốn đặt {court.name} vào {start.astimezone(__import__("zoneinfo").ZoneInfo("Asia/Ho_Chi_Minh")).strftime("%d/%m %H:%M")}.')
        db.commit()
    except IntegrityError as e:
        db.rollback()
        raise conflict_from_db(e)
    return enrich(db.scalar(booking_query().where(Booking.id==b.id)))


@router.get('/{booking_id}',response_model=BookingOut)
def get_booking(booking_id:int,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    return enrich(access_booking(db,booking_id,user))


@router.post('/{booking_id}/approve',response_model=BookingOut)
def approve_booking(booking_id:int,db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.OWNER,UserRole.ADMIN))):
    b=access_booking(db,booking_id,user,for_update=True)
    if b.court.owner_id != user.id and user.role != UserRole.ADMIN:
        raise HTTPException(403,'Chỉ chủ sân được duyệt')
    if b.status!='PENDING':
        raise HTTPException(409,'Chỉ duyệt đơn đang chờ')
    b.status='CONFIRMED'
    notify(db,b.player_id,'Đặt sân được duyệt',f'Đơn #{b.id} tại {b.court.name} đã được chủ sân chấp nhận.')
    db.commit()
    return enrich(b)


@router.post('/{booking_id}/reject',response_model=BookingOut)
def reject_booking(booking_id:int,db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.OWNER,UserRole.ADMIN))):
    b=access_booking(db,booking_id,user,for_update=True)
    if b.court.owner_id!=user.id and user.role != UserRole.ADMIN:
        raise HTTPException(403,'Chỉ chủ sân được từ chối')
    if b.status!='PENDING':
        raise HTTPException(409,'Chỉ từ chối đơn đang chờ')
    b.status='REJECTED'
    allocation=db.scalar(select(CourtAllocation).where(CourtAllocation.booking_id==b.id))
    if allocation: allocation.active=False
    notify(db,b.player_id,'Đơn đặt sân bị từ chối',f'Đơn #{b.id} tại {b.court.name} bị từ chối.')
    db.commit()
    return enrich(b)


@router.post('/{booking_id}/cancel',response_model=BookingOut)
def cancel_booking(booking_id:int,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    b=access_booking(db,booking_id,user,for_update=True)
    if b.status not in ('PENDING','CONFIRMED'):
        raise HTTPException(409,'Không thể hủy đơn này')
    if utc(b.start_at) <= datetime.now(timezone.utc):
        raise HTTPException(409,'Không thể hủy khi trận đã bắt đầu')
    b.status='CANCELLED'
    allocation=db.scalar(select(CourtAllocation).where(CourtAllocation.booking_id==b.id))
    if allocation: allocation.active=False
    pay=b.payment
    if pay and pay.status in ('PAID','SUBMITTED'): pay.status='REFUND_REVIEW'
    target=b.court.owner_id if user.id==b.player_id else b.player_id
    notify(db,target,'Đơn đặt sân đã hủy',f'Đơn #{b.id} tại {b.court.name} đã hủy. Nếu có thanh toán, cần xử lý hoàn tiền thủ công.')
    db.commit()
    return enrich(b)


@router.post('/{booking_id}/reschedule',response_model=BookingOut)
def reschedule_booking(booking_id:int,body:RescheduleIn,db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.PLAYER,UserRole.ADMIN))):
    b=access_booking(db,booking_id,user,for_update=True)
    if b.player_id != user.id and user.role != UserRole.ADMIN:
        raise HTTPException(403,'Chỉ người đặt được đổi lịch')
    if b.status not in ('PENDING','CONFIRMED'):
        raise HTTPException(409,'Không thể đổi lịch đơn này')
    pay=b.payment
    if pay and pay.status!='UNPAID':
        raise HTTPException(409,'Đã có yêu cầu thanh toán; cần liên hệ chủ sân để đổi lịch')
    alloc=db.scalar(select(CourtAllocation).where(CourtAllocation.booking_id==b.id))
    lock_court(db,b.court_id)
    start,end=check_interval(db,b.court,body.start_at,body.end_at,ignore_allocation_id=alloc.id)
    b.start_at=start;b.end_at=end;b.total_amount=fee(b.court,start,end);b.status='PENDING'
    alloc.start_at=start;alloc.end_at=end+timedelta(minutes=b.court.buffer_minutes)
    pay.amount=b.total_amount
    notify(db,b.court.owner_id,'Yêu cầu đổi lịch',f'Đơn #{b.id} đã đổi khung giờ, cần duyệt lại.')
    try: db.commit()
    except IntegrityError as e:
        db.rollback();raise conflict_from_db(e)
    return enrich(b)


@router.post('/{booking_id}/payment-submit',response_model=BookingOut)
def submit_demo_payment(booking_id:int,body:PaymentSubmitIn | None = None,db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.PLAYER,UserRole.ADMIN))):
    b=access_booking(db,booking_id,user,for_update=True)
    if b.player_id!=user.id and user.role!=UserRole.ADMIN:
        raise HTTPException(403,'Chỉ người đặt được khai báo thanh toán')
    if b.status!='CONFIRMED':
        raise HTTPException(409,'Đơn chưa được chủ sân duyệt')
    pay=b.payment
    if pay.status not in ('UNPAID','SUBMITTED'):
        raise HTTPException(409,'Thanh toán không ở trạng thái hợp lệ')
    # Older clients may still send a reference. Only the server assigns it.
    if not pay.reference:
        pay.reference = transfer_reference(b.id)
    pay.status = 'SUBMITTED'
    pay.updated_at = datetime.now(timezone.utc)
    notify(db,b.court.owner_id,'Chờ xác minh thanh toán',f'Đơn #{b.id} khai báo chuyển khoản mã {pay.reference}. Đây là mô phỏng, chưa kiểm tra tiền thật.')
    db.commit()
    return enrich(b)


@router.post('/{booking_id}/payment-confirm',response_model=BookingOut)
def confirm_demo_payment(booking_id:int,db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.OWNER,UserRole.ADMIN))):
    b=access_booking(db,booking_id,user,for_update=True)
    if b.court.owner_id!=user.id and user.role!=UserRole.ADMIN:
        raise HTTPException(403,'Chỉ chủ sân xác nhận')
    pay=b.payment
    if b.status!='CONFIRMED' or pay.status!='SUBMITTED':
        raise HTTPException(409,'Chỉ xác nhận được yêu cầu thanh toán của đơn đã duyệt')
    pay.status='PAID';pay.updated_at=datetime.now(timezone.utc)
    notify(db,b.player_id,'Đã xác nhận thanh toán (demo)',f'Chủ sân đã xác nhận thanh toán mô phỏng cho đơn #{b.id}.')
    db.commit()
    return enrich(b)
