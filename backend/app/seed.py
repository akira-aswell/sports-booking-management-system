"""Idempotent local demo: accounts, sports, courts, reservations, teams and tournaments.
Only enabled with APP_ENV=development + SEED_DEMO_DATA=true.
"""
from datetime import datetime, time, timedelta, timezone
from decimal import Decimal
from zoneinfo import ZoneInfo
from sqlalchemy import select
from app.services.payments import transfer_reference
from app.core.config import settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models import (Booking, Court, CourtAllocation, Match, Notification, OperatingHour,
                        Payment, Sport, Team, TeamMember, Tournament, TournamentRegistration, User, UserRole)

VN = ZoneInfo('Asia/Ho_Chi_Minh')

DEMO_USERS = [
    ('owner@demo.example.com', 'Nguyễn Văn Minh', UserRole.OWNER),
    ('owner2@demo.example.com', 'Trần Thu Hà', UserRole.OWNER),
    ('player@demo.example.com', 'Lê Quang Nam', UserRole.PLAYER),
    ('player2@demo.example.com', 'Ngô Thùy Linh', UserRole.PLAYER),
    ('player3@demo.example.com', 'Phạm Hoàng Anh', UserRole.PLAYER),
    ('organizer@demo.example.com', 'Hoàng Gia Bảo', UserRole.ORGANIZER),
    ('admin@demo.example.com', 'Quản trị hệ thống', UserRole.ADMIN),
]

COURTS = [
    ('Sân bóng Minh Khai','Bóng đá','Hai Bà Trưng','120 Minh Khai, Hà Nội',250000),
    ('Cầu lông Hoàng Mai','Cầu lông','Hoàng Mai','36 Giải Phóng, Hà Nội',100000),
    ('Tennis Tây Hồ','Tennis','Tây Hồ','18 Xuân Diệu, Hà Nội',320000),
    ('Pickleball Cầu Giấy','Pickleball','Cầu Giấy','55 Trần Duy Hưng, Hà Nội',180000),
    ('Sân bóng Mỹ Đình','Bóng đá','Nam Từ Liêm','6 Lê Đức Thọ, Hà Nội',390000),
    ('Cầu lông Trần Duy Hưng','Cầu lông','Cầu Giấy','90 Trần Duy Hưng, Hà Nội',120000),
    ('Sân bóng rổ Bách Khoa','Bóng rổ','Hai Bà Trưng','1 Đại Cồ Việt, Hà Nội',210000),
    ('Tennis Nguyễn Chí Thanh','Tennis','Đống Đa','79 Nguyễn Chí Thanh, Hà Nội',300000),
    ('Pickleball Long Biên','Pickleball','Long Biên','12 Nguyễn Văn Cừ, Hà Nội',175000),
    ('Sân bóng Thanh Xuân','Bóng đá','Thanh Xuân','98 Nguyễn Trãi, Hà Nội',280000),
    ('Bóng chuyền Nghĩa Tân','Bóng chuyền','Cầu Giấy','27 Nghĩa Tân, Hà Nội',160000),
    ('Cầu lông Hà Đông','Cầu lông','Hà Đông','25 Trần Phú, Hà Nội',90000),
]


def local_dt(day_offset:int, hour:int, minute:int=0) -> datetime:
    d=(datetime.now(VN)+timedelta(days=day_offset)).date()
    return datetime.combine(d,time(hour,minute),VN).astimezone(timezone.utc)


def seed_demo():
    if settings.app_env!='development' or not settings.seed_demo_data:
        print('Seed skipped; only enabled for development.');return
    with SessionLocal() as db:
        for email,name,role in DEMO_USERS:
            if not db.scalar(select(User.id).where(User.email==email)):
                db.add(User(email=email,full_name=name,role=role,password_hash=hash_password('Demo123!')))
        for name in ['Bóng đá','Cầu lông','Bóng rổ','Tennis','Pickleball','Bóng chuyền']:
            if not db.scalar(select(Sport.id).where(Sport.name==name)):
                db.add(Sport(name=name))
        db.commit()
        users={u.email:u for u in db.scalars(select(User)).all()}
        sports={s.name:s for s in db.scalars(select(Sport)).all()}
        for i,(name,sport_name,district,address,price) in enumerate(COURTS):
            if db.scalar(select(Court.id).where(Court.name==name)):continue
            owner=users['owner@demo.example.com'] if i<6 else users['owner2@demo.example.com']
            court=Court(owner_id=owner.id,sport_id=sports[sport_name].id,name=name,address=address,
                        district=district,price_per_hour=Decimal(price),min_duration_minutes=60,
                        buffer_minutes=0,description=f'Sân {sport_name.lower()} tại {district}, cơ sở vật chất phù hợp giao hữu và luyện tập.')
            court.operating_hours=[OperatingHour(weekday=j,open_time=time(6),close_time=time(22)) for j in range(7)]
            db.add(court)
        db.commit()
        courts={c.name:c for c in db.scalars(select(Court)).all()}
        # Remove outdated Sprint 1 placeholder text without changing user-edited descriptions.
        for c in courts.values():
            if 'Chưa hỗ trợ đặt sân thực tế' in c.description:
                c.description=f'Sân thể thao tại {c.district}. Hỗ trợ đặt sân và tra cứu lịch demo.'
        db.commit()
        player1=users['player@demo.example.com'];player2=users['player2@demo.example.com']
        demo_bookings=[
            ('Sân bóng Minh Khai',player1,1,18,19,'CONFIRMED','UNPAID'),
            ('Sân bóng Minh Khai',player2,1,19,20,'PENDING','UNPAID'),
            ('Cầu lông Hoàng Mai',player1,2,18,19,'CONFIRMED','SUBMITTED'),
            ('Pickleball Cầu Giấy',player2,2,19,20,'CONFIRMED','PAID'),
            ('Tennis Tây Hồ',player1,3,17,18,'PENDING','UNPAID'),
            ('Sân bóng Mỹ Đình',player2,4,19,20,'CONFIRMED','PAID'),
            ('Sân bóng rổ Bách Khoa',player1,5,18,19,'CONFIRMED','PAID'),
            ('Cầu lông Trần Duy Hưng',player2,6,19,20,'PENDING','UNPAID'),
        ]
        for name,player,days,h1,h2,status,payment_status in demo_bookings:
            court=courts[name];start=local_dt(days,h1);end=local_dt(days,h2)
            if db.scalar(select(Booking.id).where(Booking.court_id==court.id,Booking.player_id==player.id,
               Booking.note=='Dữ liệu mẫu để demo.')):continue
            b=Booking(court_id=court.id,player_id=player.id,start_at=start,end_at=end,status=status,
                      total_amount=court.price_per_hour,note='Dữ liệu mẫu để demo.',created_at=datetime.now(timezone.utc))
            db.add(b);db.flush()
            db.add(CourtAllocation(court_id=court.id,booking_id=b.id,start_at=start,end_at=end,active=True))
            db.add(Payment(booking_id=b.id,amount=b.total_amount,status=payment_status,method='DEMO_TRANSFER',
                           reference=transfer_reference(b.id, court.sport.name, court.district, player.full_name)))
        db.commit()
        team_names=['FC Bách Khoa','FC Cầu Giấy','Hà Nội Tigers','Những Chiến Binh','Đội Sấm Sét','Sân Cỏ Xanh']
        teams={}
        for i,name in enumerate(team_names):
            t=db.scalar(select(Team).where(Team.name==name))
            if not t:
                captain=player1 if i%2==0 else player2
                t=Team(name=name,captain_id=captain.id,description='Đội bóng phong trào tại Hà Nội.')
                t.members=[TeamMember(name=f'Thành viên {j+1} - {name}',jersey_number=j+1) for j in range(5)]
                db.add(t)
            teams[name]=t
        db.commit()
        org=users['organizer@demo.example.com']
        t=db.scalar(select(Tournament).where(Tournament.name=='Cúp Bóng Đá Phong Trào Hà Nội 2026'))
        if not t:
            t=Tournament(name='Cúp Bóng Đá Phong Trào Hà Nội 2026',organizer_id=org.id,
                         sport_id=sports['Bóng đá'].id,description='Giải bóng đá 4 đội vòng tròn một lượt. Dữ liệu mẫu.',
                         format='ROUND_ROBIN',status='IN_PROGRESS',max_teams=8,
                         starts_at=local_dt(-3,6),ends_at=local_dt(14,22),location='Hà Nội')
            db.add(t);db.flush()
            for name in team_names[:4]:db.add(TournamentRegistration(tournament_id=t.id,team_id=teams[name].id,status='APPROVED'))
            db.commit()
            pairs=[(1,'FC Bách Khoa','FC Cầu Giấy'),(1,'Hà Nội Tigers','Những Chiến Binh'),
                   (2,'FC Bách Khoa','Hà Nội Tigers'),(2,'FC Cầu Giấy','Những Chiến Binh'),
                   (3,'FC Bách Khoa','Những Chiến Binh'),(3,'FC Cầu Giấy','Hà Nội Tigers')]
            for i,(rd,a,b) in enumerate(pairs):
                m=Match(tournament_id=t.id,home_team_id=teams[a].id,away_team_id=teams[b].id,
                        round_number=rd,status='PLANNED')
                if i<2:
                    start=local_dt(-1,18+i);end=start+timedelta(hours=1)
                    m.court_id=courts['Sân bóng Minh Khai'].id;m.start_at=start;m.end_at=end
                    m.home_score=2 if i==0 else 1;m.away_score=1 if i==0 else 1;m.status='FINISHED'
                elif i==2:
                    start=local_dt(7,18);end=start+timedelta(hours=1)
                    m.court_id=courts['Sân bóng Minh Khai'].id;m.start_at=start;m.end_at=end;m.status='SCHEDULED'
                db.add(m);db.flush()
                if m.start_at is not None:
                    db.add(CourtAllocation(court_id=m.court_id,match_id=m.id,start_at=m.start_at,end_at=m.end_at,active=True))
            db.commit()
        if not db.scalar(select(Tournament.id).where(Tournament.name=='Giải Cầu Lông Cuối Tuần')):
            t2=Tournament(name='Giải Cầu Lông Cuối Tuần',organizer_id=org.id,
                sport_id=sports['Cầu lông'].id,description='Đăng ký đội để tham gia giải cuối tuần.',
                format='KNOCKOUT',status='OPEN',max_teams=8,
                starts_at=local_dt(18,6),ends_at=local_dt(20,22),location='Quận Hoàng Mai, Hà Nội')
            db.add(t2);db.commit()
        if not db.scalar(select(Notification.id).where(Notification.title=='Chào mừng đến DatSân')):
            for u in users.values():
                db.add(Notification(user_id=u.id,title='Chào mừng đến DatSân',message='Tài khoản demo sẵn sàng. Hãy thử tìm sân hoặc quản lý giải đấu.',read=False))
            db.commit()
    print('Demo seed OK: 7 users, 6 sports, 12 courts, 8 bookings, 6 teams, 2 tournaments, 6 matches (idempotent).')


if __name__=='__main__': seed_demo()
