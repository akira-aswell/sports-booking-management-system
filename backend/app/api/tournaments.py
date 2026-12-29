from datetime import datetime, timedelta
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.api.courts import court_stmt
from app.core.security import get_current_user, require_roles
from app.db.session import get_db
from app.models import (Court, CourtAllocation, Match, Sport, Team, TeamMember, Tournament, TournamentRegistration, User, UserRole)
from app.schemas import (MatchOut, MatchScheduleIn, MemberIn, MemberOut, RegistrationIn, RegistrationOut, ScoreIn,
                         StandingOut, TeamIn, TeamOut, TournamentIn, TournamentOut, TournamentPatch)
from app.services.scheduling import check_interval, conflict_from_db, notify, utc, lock_court

router=APIRouter(tags=['Tournaments & Teams'])


def team_out(t:Team) -> TeamOut:
    return TeamOut(id=t.id,name=t.name,description=t.description,captain_id=t.captain_id,
                   captain_name=t.captain.full_name,members=[MemberOut.model_validate(m) for m in t.members])


def tournament_out(db:Session,t:Tournament) -> TournamentOut:
    count=db.scalar(select(func.count()).select_from(TournamentRegistration).where(
        TournamentRegistration.tournament_id==t.id,TournamentRegistration.status=='APPROVED')) or 0
    return TournamentOut(id=t.id,organizer_id=t.organizer_id,sport_id=t.sport_id,name=t.name,
        description=t.description,format=t.format,status=t.status,max_teams=t.max_teams,
        starts_at=utc(t.starts_at),ends_at=utc(t.ends_at),location=t.location,
        sport_name=t.sport.name,organizer_name=t.organizer.full_name,approved_teams=count)


def match_out(m:Match) -> MatchOut:
    return MatchOut(id=m.id,tournament_id=m.tournament_id,
        home_team_id=m.home_team_id,away_team_id=m.away_team_id,
        home_team_name=m.home_team.name,away_team_name=m.away_team.name,
        round_number=m.round_number,court_id=m.court_id,court_name=m.court.name if m.court else None,
        start_at=utc(m.start_at) if m.start_at else None,
        end_at=utc(m.end_at) if m.end_at else None,
        home_score=m.home_score,away_score=m.away_score,status=m.status)


def reg_out(r:TournamentRegistration) -> RegistrationOut:
    return RegistrationOut(id=r.id,tournament_id=r.tournament_id,team_id=r.team_id,
                           team_name=r.team.name,status=r.status)


def get_tournament(db:Session,id:int) -> Tournament:
    t=db.scalar(select(Tournament).options(selectinload(Tournament.sport),selectinload(Tournament.organizer)).where(Tournament.id==id))
    if not t: raise HTTPException(404,'Không tìm thấy giải đấu')
    return t


def get_team(db:Session,id:int) -> Team:
    t=db.scalar(select(Team).options(selectinload(Team.captain),selectinload(Team.members)).where(Team.id==id))
    if not t: raise HTTPException(404,'Không tìm thấy đội')
    return t


def require_organizer(t:Tournament,u:User):
    if t.organizer_id!=u.id and u.role!=UserRole.ADMIN:
        raise HTTPException(403,'Chỉ Ban tổ chức giải được sử dụng chức năng này')


def get_match(db:Session,id:int) -> Match:
    m=db.scalar(select(Match).options(selectinload(Match.home_team),selectinload(Match.away_team),selectinload(Match.court)).where(Match.id==id))
    if not m: raise HTTPException(404,'Không tìm thấy trận đấu')
    return m


@router.get('/teams',response_model=list[TeamOut])
def list_teams(db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    q=select(Team).options(selectinload(Team.captain),selectinload(Team.members)).order_by(Team.id.desc()).limit(100)
    if user.role!=UserRole.ADMIN:
        q=q.where(Team.captain_id==user.id)
    return [team_out(t) for t in db.scalars(q).all()]


@router.post('/teams',response_model=TeamOut,status_code=201)
def create_team(body:TeamIn,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    t=Team(captain_id=user.id,**body.model_dump());db.add(t);db.commit()
    return team_out(get_team(db,t.id))


@router.get('/teams/{team_id}',response_model=TeamOut)
def detail_team(team_id:int,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    t=get_team(db,team_id)
    if t.captain_id!=user.id and user.role!=UserRole.ADMIN:
        raise HTTPException(403,'Chỉ đội trưởng hoặc Admin được xem chi tiết danh sách thành viên')
    return team_out(t)


@router.post('/teams/{team_id}/members',response_model=TeamOut)
def add_member(team_id:int,body:MemberIn,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    t=get_team(db,team_id)
    if t.captain_id!=user.id and user.role!=UserRole.ADMIN: raise HTTPException(403,'Chỉ đội trưởng được sửa danh sách đội')
    if len(t.members)>=40: raise HTTPException(409,'Đội vượt quá 40 thành viên')
    if any(x.name.casefold()==body.name.casefold() for x in t.members): raise HTTPException(409,'Tên thành viên đã tồn tại')
    t.members.append(TeamMember(**body.model_dump()))
    try: db.commit()
    except IntegrityError: db.rollback();raise HTTPException(409,'Thành viên đã tồn tại')
    return team_out(t)


@router.delete('/teams/{team_id}/members/{member_id}',status_code=204)
def remove_member(team_id:int,member_id:int,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    t=get_team(db,team_id)
    if t.captain_id!=user.id and user.role!=UserRole.ADMIN: raise HTTPException(403,'Chỉ đội trưởng được sửa đội')
    member=db.get(TeamMember,member_id)
    if not member or member.team_id!=team_id: raise HTTPException(404,'Không tìm thấy thành viên')
    db.delete(member);db.commit()


@router.get('/tournaments',response_model=list[TournamentOut])
def list_tournaments(db:Session=Depends(get_db)):
    ts=db.scalars(select(Tournament).options(selectinload(Tournament.sport),selectinload(Tournament.organizer)).order_by(Tournament.starts_at.desc()).limit(100)).all()
    return [tournament_out(db,t) for t in ts]


@router.post('/tournaments',response_model=TournamentOut,status_code=201)
def create_tournament(body:TournamentIn,db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.ORGANIZER,UserRole.ADMIN))):
    sport=db.get(Sport,body.sport_id)
    if not sport or not sport.active: raise HTTPException(422,'Môn thể thao không hợp lệ')
    t=Tournament(organizer_id=user.id,**body.model_dump(),status='OPEN')
    t.starts_at, t.ends_at = utc(t.starts_at), utc(t.ends_at)
    db.add(t);db.commit()
    return tournament_out(db,get_tournament(db,t.id))


@router.get('/tournaments/{id}',response_model=TournamentOut)
def detail_tournament(id:int,db:Session=Depends(get_db)):
    return tournament_out(db,get_tournament(db,id))


@router.patch('/tournaments/{id}/status',response_model=TournamentOut)
def set_status(id:int,body:TournamentPatch,db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.ORGANIZER,UserRole.ADMIN))):
    t=get_tournament(db,id);require_organizer(t,user)
    db.execute(select(Tournament.id).where(Tournament.id==id).with_for_update()).scalar_one()
    db.refresh(t)
    if t.status in ('CANCELLED','COMPLETED') and body.status!=t.status:
        raise HTTPException(409,'Giải đã kết thúc hoặc hủy không thể thay đổi trạng thái')
    if body.status == 'OPEN' and t.status!='OPEN':
        raise HTTPException(409,'Không thể mở đăng ký lại sau khi xếp lịch')
    if body.status == 'IN_PROGRESS' and t.status!='IN_PROGRESS':
        raise HTTPException(409,'Hãy dùng chức năng sinh lịch thi đấu để bắt đầu giải')
    if body.status == 'COMPLETED':
        all_matches=db.scalars(select(Match).where(Match.tournament_id==id)).all()
        if not all_matches or any(m.status!='FINISHED' for m in all_matches):
            raise HTTPException(409,'Phải hoàn tất tất cả các trận trước khi kết thúc giải')
    t.status=body.status
    if body.status=='CANCELLED':
        matches=db.scalars(select(Match).where(Match.tournament_id==id)).all()
        for m in matches:
            allocation=db.scalar(select(CourtAllocation).where(CourtAllocation.match_id==m.id))
            if allocation: allocation.active=False
            if m.status!='FINISHED': m.status='CANCELLED'
    db.commit();return tournament_out(db,t)


@router.get('/tournaments/{id}/registrations',response_model=list[RegistrationOut])
def registrations(id:int,db:Session=Depends(get_db)):
    get_tournament(db,id)
    regs=db.scalars(select(TournamentRegistration).options(selectinload(TournamentRegistration.team)).where(
        TournamentRegistration.tournament_id==id).order_by(TournamentRegistration.id)).all()
    return [reg_out(r) for r in regs]


@router.post('/tournaments/{id}/register',response_model=RegistrationOut,status_code=201)
def register(id:int,body:RegistrationIn,db:Session=Depends(get_db),user:User=Depends(get_current_user)):
    t=get_tournament(db,id);team=get_team(db,body.team_id)
    if team.captain_id!=user.id and user.role!=UserRole.ADMIN: raise HTTPException(403,'Chỉ đội trưởng được đăng ký đội')
    if t.status!='OPEN': raise HTTPException(409,'Giải đấu đã đóng đăng ký')
    db.execute(select(Tournament.id).where(Tournament.id==id).with_for_update()).scalar_one()
    db.refresh(t)
    if t.status!='OPEN': raise HTTPException(409,'Giải đấu đã đóng đăng ký')
    if db.scalar(select(TournamentRegistration.id).where(TournamentRegistration.team_id==team.id,TournamentRegistration.tournament_id==id)):
        raise HTTPException(409,'Đội đã đăng ký giải đấu')
    count=db.scalar(select(func.count()).select_from(TournamentRegistration).where(
        TournamentRegistration.tournament_id==id,TournamentRegistration.status.in_(['PENDING','APPROVED']))) or 0
    if count >= t.max_teams: raise HTTPException(409,'Giải đã đủ số lượng đội')
    r=TournamentRegistration(team_id=team.id,tournament_id=id,status='PENDING');db.add(r)
    notify(db,t.organizer_id,'Đội đăng ký giải đấu',f'Đội {team.name} đăng ký giải {t.name}.')
    db.commit();return reg_out(db.scalar(select(TournamentRegistration).options(selectinload(TournamentRegistration.team)).where(TournamentRegistration.id==r.id)))


@router.post('/tournaments/{id}/registrations/{registration_id}/{decision}',response_model=RegistrationOut)
def decide_registration(id:int,registration_id:int,decision:str,db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.ORGANIZER,UserRole.ADMIN))):
    t=get_tournament(db,id);require_organizer(t,user)
    db.execute(select(Tournament.id).where(Tournament.id==id).with_for_update()).scalar_one()
    db.refresh(t)
    if decision not in ('approve','reject'): raise HTTPException(422,'Dùng approve hoặc reject')
    if t.status!='OPEN': raise HTTPException(409,'Giải đấu không còn mở đăng ký')
    r=db.scalar(select(TournamentRegistration).options(selectinload(TournamentRegistration.team)).where(
        TournamentRegistration.id==registration_id,TournamentRegistration.tournament_id==id))
    if not r: raise HTTPException(404,'Không có yêu cầu đăng ký')
    if r.status!='PENDING': raise HTTPException(409,'Yêu cầu đã được xử lý')
    if decision=='approve' and db.scalar(select(func.count()).select_from(TournamentRegistration).where(
        TournamentRegistration.tournament_id==id,TournamentRegistration.status=='APPROVED'))>=t.max_teams:
        raise HTTPException(409,'Giải đã đủ đội được duyệt')
    r.status='APPROVED' if decision=='approve' else 'REJECTED'
    notify(db,r.team.captain_id,'Kết quả đăng ký giải',f'Đội {r.team.name} được {"duyệt" if decision=="approve" else "từ chối"} tại giải {t.name}.')
    db.commit();return reg_out(r)


def round_robin_pairs(ids: list[int]) -> list[tuple[int,int,int]]:
    """Circle method: per-round unique teams; a None represents a bye."""
    order=list(ids)
    if len(order)%2: order.append(None)
    rounds=[]
    for rd in range(len(order)-1):
        for i in range(len(order)//2):
            a,b=order[i],order[-1-i]
            if a is not None and b is not None:
                rounds.append((rd+1,a,b) if (rd+i)%2==0 else (rd+1,b,a))
        order=[order[0],order[-1],*order[1:-1]]
    return rounds


@router.post('/tournaments/{id}/generate-fixtures',response_model=list[MatchOut])
def generate_fixtures(id:int,db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.ORGANIZER,UserRole.ADMIN))):
    t=get_tournament(db,id);require_organizer(t,user)
    db.execute(select(Tournament.id).where(Tournament.id==id).with_for_update()).scalar_one()
    db.refresh(t)
    if t.status!='OPEN': raise HTTPException(409,'Chỉ được xếp trận khi giải còn mở đăng ký')
    if db.scalar(select(Match.id).where(Match.tournament_id==id)):
        raise HTTPException(409,'Đã có lịch thi đấu, không thể tạo trùng')
    ids=db.scalars(select(TournamentRegistration.team_id).where(
        TournamentRegistration.tournament_id==id,TournamentRegistration.status=='APPROVED').order_by(TournamentRegistration.id)).all()
    if len(ids)<2: raise HTTPException(409,'Cần ít nhất hai đội được duyệt')
    if t.format=='KNOCKOUT':
        if len(ids)&(len(ids)-1): raise HTTPException(422,'Loại trực tiếp yêu cầu số đội 2, 4, 8, 16 hoặc 32')
        pairs=[(1,ids[i],ids[i+1]) for i in range(0,len(ids),2)]
    else:
        pairs=round_robin_pairs(ids)
    for round_number,home,away in pairs:
        db.add(Match(tournament_id=id,home_team_id=home,away_team_id=away,round_number=round_number,status='PLANNED'))
    t.status='IN_PROGRESS'
    db.commit()
    return list_matches(id,db)


@router.get('/tournaments/{id}/matches',response_model=list[MatchOut])
def list_matches(id:int,db:Session=Depends(get_db)):
    get_tournament(db,id)
    rows=db.scalars(select(Match).options(selectinload(Match.home_team),selectinload(Match.away_team),selectinload(Match.court)).where(
        Match.tournament_id==id).order_by(Match.round_number,Match.id)).all()
    return [match_out(m) for m in rows]


@router.post('/tournaments/{id}/matches/{match_id}/schedule',response_model=MatchOut)
def schedule_match(id:int,match_id:int,body:MatchScheduleIn,db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.ORGANIZER,UserRole.ADMIN))):
    t=get_tournament(db,id);require_organizer(t,user)
    db.execute(select(Tournament.id).where(Tournament.id==id).with_for_update()).scalar_one()
    db.refresh(t)
    if t.status!='IN_PROGRESS': raise HTTPException(409,'Giải không ở trạng thái diễn ra')
    m=get_match(db,match_id)
    if m.tournament_id!=id: raise HTTPException(404,'Trận không thuộc giải này')
    if m.status in ('FINISHED','CANCELLED'): raise HTTPException(409,'Không thể đổi lịch trận đã kết thúc')
    court=db.scalar(court_stmt().where(Court.id==body.court_id))
    if not court: raise HTTPException(404,'Không tìm thấy sân')
    if court.sport_id!=t.sport_id: raise HTTPException(422,'Môn thể thao của sân không khớp giải đấu')
    allocation=db.scalar(select(CourtAllocation).where(CourtAllocation.match_id==m.id))
    lock_court(db,court.id)
    start,end=check_interval(db,court,body.start_at,body.end_at,ignore_allocation_id=allocation.id if allocation else None)
    if start<utc(t.starts_at) or end>utc(t.ends_at): raise HTTPException(422,'Trận phải nằm trong thời gian giải đấu')
    # Prevent a team being scheduled for two simultaneous matches, even at different courts.
    others=db.scalars(select(Match).where(Match.tournament_id==id,Match.id!=m.id,
        Match.status=='SCHEDULED',Match.start_at<end,Match.end_at>start)).all()
    if any(m.home_team_id in (other.home_team_id,other.away_team_id) or m.away_team_id in (other.home_team_id,other.away_team_id) for other in others):
        raise HTTPException(409,'Một đội đang có trận thi đấu trùng giờ')
    m.court=court;m.start_at=start;m.end_at=end;m.status='SCHEDULED'
    if allocation:
        allocation.court_id=court.id;allocation.start_at=start;allocation.end_at=end+timedelta(minutes=court.buffer_minutes);allocation.active=True
    else:
        db.add(CourtAllocation(court_id=court.id,match_id=m.id,start_at=start,end_at=end+timedelta(minutes=court.buffer_minutes),active=True))
    try: db.commit()
    except IntegrityError as e: db.rollback();raise conflict_from_db(e)
    return match_out(m)


@router.post('/tournaments/{id}/matches/{match_id}/score',response_model=MatchOut)
def score_match(id:int,match_id:int,body:ScoreIn,db:Session=Depends(get_db),user:User=Depends(require_roles(UserRole.ORGANIZER,UserRole.ADMIN))):
    t=get_tournament(db,id);require_organizer(t,user)
    db.execute(select(Tournament.id).where(Tournament.id==id).with_for_update()).scalar_one()
    db.refresh(t)
    if t.status!='IN_PROGRESS': raise HTTPException(409,'Giải không ở trạng thái diễn ra')
    m=get_match(db,match_id)
    if m.tournament_id!=id: raise HTTPException(404,'Trận không thuộc giải này')
    if m.status not in ('SCHEDULED','FINISHED'): raise HTTPException(409,'Phải phân sân trước khi cập nhật tỷ số')
    if t.format=='KNOCKOUT' and body.home_score==body.away_score:
        raise HTTPException(422,'Trận loại trực tiếp không được hòa; nhập kết quả sau loạt luân lưu')
    if t.format=='KNOCKOUT' and db.scalar(select(Match.id).where(
        Match.tournament_id==id,Match.round_number>m.round_number).limit(1)):
        raise HTTPException(409,'Không thể sửa tỷ số vòng trước sau khi đã xếp vòng tiếp theo')
    m.home_score=body.home_score;m.away_score=body.away_score;m.status='FINISHED'
    db.flush()
    if t.format=='KNOCKOUT':
        current=db.scalars(select(Match).where(
            Match.tournament_id==id,Match.round_number==m.round_number).order_by(Match.id)).all()
        if all(x.status=='FINISHED' for x in current):
            if len(current)==1:
                t.status='COMPLETED'
            else:
                winners=[x.home_team_id if x.home_score>x.away_score else x.away_team_id for x in current]
                for i in range(0,len(winners),2):
                    db.add(Match(tournament_id=id,home_team_id=winners[i],away_team_id=winners[i+1],
                                 round_number=m.round_number+1,status='PLANNED'))
    else:
        if not db.scalar(select(Match.id).where(Match.tournament_id==id,Match.status!='FINISHED').limit(1)):
            t.status='COMPLETED'
    db.commit();return match_out(m)


@router.get('/tournaments/{id}/standings',response_model=list[StandingOut])
def standings(id:int,db:Session=Depends(get_db)):
    t=get_tournament(db,id)
    regs=db.scalars(select(TournamentRegistration).options(selectinload(TournamentRegistration.team)).where(
        TournamentRegistration.tournament_id==id,TournamentRegistration.status=='APPROVED')).all()
    rows={r.team_id: {'team_id':r.team_id,'team_name':r.team.name,'played':0,'won':0,'drawn':0,'lost':0,
                      'goals_for':0,'goals_against':0,'goal_difference':0,'points':0} for r in regs}
    for m in db.scalars(select(Match).where(Match.tournament_id==id,Match.status=='FINISHED')).all():
        if m.home_team_id not in rows or m.away_team_id not in rows: continue
        a,b=rows[m.home_team_id],rows[m.away_team_id]
        a['played']+=1;b['played']+=1
        a['goals_for']+=m.home_score;a['goals_against']+=m.away_score
        b['goals_for']+=m.away_score;b['goals_against']+=m.home_score
        if m.home_score>m.away_score: a['won']+=1;a['points']+=3;b['lost']+=1
        elif m.home_score<m.away_score: b['won']+=1;b['points']+=3;a['lost']+=1
        else: a['drawn']+=1;b['drawn']+=1;a['points']+=1;b['points']+=1
    for row in rows.values(): row['goal_difference']=row['goals_for']-row['goals_against']
    return [StandingOut(**v) for v in sorted(rows.values(),key=lambda x:(-x['points'],-x['goal_difference'],-x['goals_for'],x['team_name']))]
