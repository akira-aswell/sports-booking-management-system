from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo

TZ=ZoneInfo('Asia/Ho_Chi_Minh')


def at(day,hour,minute=0):
    target=(datetime.now(TZ)+timedelta(days=day)).date()
    return datetime.combine(target,time(hour,minute),tzinfo=TZ).isoformat()


def court(client, auth, payload):
    r=client.post('/api/courts',json=payload,headers=auth())
    assert r.status_code==201,r.text
    return r.json()['id']


def test_book_approve_pay_reschedule_cancel_and_conflicts(client,auth,court_payload):
    cid=court(client,auth,court_payload)
    p=auth('player@tests.example.com')
    owner=auth()
    book={'court_id':cid,'start_at':at(5,18),'end_at':at(5,19),'note':'Đá giao hữu'}
    r=client.post('/api/bookings',json=book,headers=p)
    assert r.status_code==201,r.text
    b=r.json();bid=b['id']
    assert b['status']=='PENDING' and b['payment_status']=='UNPAID'
    same=client.post('/api/bookings',json=book,headers=p)
    assert same.status_code==409,same.text
    availability=client.get(f'/api/courts/{cid}/availability',params={'date':(datetime.now(TZ)+timedelta(days=5)).date().isoformat()}).json()
    assert any(x['reason']=='Đã đặt / Lịch thi đấu' for x in availability['slots'])
    assert client.post(f'/api/bookings/{bid}/approve',headers=p).status_code==403
    assert client.post(f'/api/bookings/{bid}/approve',headers=owner).status_code==200
    # Move booking, requiring owner re-approval.
    r=client.post(f'/api/bookings/{bid}/reschedule',headers=p,json={'start_at':at(6,18),'end_at':at(6,19)})
    assert r.status_code==200,r.text
    assert r.json()['status']=='PENDING'
    # Original slot is free again
    assert client.post('/api/bookings',json=book,headers=p).status_code==201
    assert client.post(f'/api/bookings/{bid}/approve',headers=owner).status_code==200
    r=client.post(f'/api/bookings/{bid}/payment-submit',headers=p,json={'reference':'DEMO123'})
    assert r.status_code==200 and r.json()['payment_status']=='SUBMITTED',r.text
    r=client.post(f'/api/bookings/{bid}/payment-confirm',headers=owner)
    assert r.status_code==200 and r.json()['payment_status']=='PAID',r.text
    r=client.post(f'/api/bookings/{bid}/cancel',headers=p)
    assert r.status_code==200 and r.json()['payment_status']=='REFUND_REVIEW',r.text
    assert len(client.get('/api/notifications',headers=p).json())>0
    assert len(client.get('/api/bookings?scope=owner',headers=owner).json())==2


def test_permissions_admin_and_maintenance(client,auth,court_payload):
    cid=court(client,auth,court_payload)
    p=auth('player@tests.example.com')
    other=auth('owner2@tests.example.com')
    r=client.post('/api/bookings',headers=p,json={'court_id':cid,'start_at':at(4,18),'end_at':at(4,19)})
    assert r.status_code==201
    bid=r.json()['id']
    assert client.post(f'/api/bookings/{bid}/approve',headers=other).status_code==403
    assert client.post(f'/api/courts/{cid}/maintenance',headers=auth(),json={
        'start_at':at(4,18),'end_at':at(4,19),'reason':'Bảo trì'}).status_code==409
    assert client.get('/api/admin/overview',headers=p).status_code==403
    admin=auth('admin@tests.example.com')
    assert client.get('/api/admin/overview',headers=admin).status_code==200
    assert client.patch('/api/admin/users/1/active',json={'active':False},headers=admin).status_code==409
    assert client.get('/api/teams',headers=auth()).status_code==200


def test_tournament_registration_fixture_scores_and_slot_conflict(client,auth,court_payload):
    cid=court(client,auth,court_payload)
    # No organizer in old test fixture: admin can create the tournament.
    admin=auth('admin@tests.example.com')
    player=auth('player@tests.example.com')
    t=client.post('/api/tournaments',headers=admin,json={
        'name':'Giải bóng đá thử nghiệm','sport_id':1,'format':'ROUND_ROBIN','max_teams':4,
        'starts_at':at(3,6),'ends_at':at(15,22),'location':'Hà Nội'
    })
    assert t.status_code==201,t.text
    tid=t.json()['id']
    team_ids=[]
    for name in ['Đội Alpha','Đội Bravo','Đội Charlie','Đội Delta']:
        result=client.post('/api/teams',headers=player,json={'name':name})
        assert result.status_code==201,result.text
        team_ids.append(result.json()['id'])
    assert client.post(f'/api/teams/{team_ids[0]}/members',headers=player,json={'name':'Nguyễn Văn A','jersey_number':7}).status_code==200
    for id in team_ids:
        reg=client.post(f'/api/tournaments/{tid}/register',headers=player,json={'team_id':id})
        assert reg.status_code==201,reg.text
        r=client.post(f'/api/tournaments/{tid}/registrations/{reg.json()["id"]}/approve',headers=admin)
        assert r.status_code==200,r.text
    matches=client.post(f'/api/tournaments/{tid}/generate-fixtures',headers=admin)
    assert matches.status_code==200,matches.text
    assert len(matches.json())==6
    scheduled=client.post(f'/api/tournaments/{tid}/matches/{matches.json()[0]["id"]}/schedule',headers=admin,json={
        'court_id':cid,'start_at':at(5,18),'end_at':at(5,19)})
    assert scheduled.status_code==200,scheduled.text
    assert client.post('/api/bookings',headers=player,json={
        'court_id':cid,'start_at':at(5,18),'end_at':at(5,19)}).status_code==409
    scored=client.post(f'/api/tournaments/{tid}/matches/{matches.json()[0]["id"]}/score',headers=admin,json={
        'home_score':3,'away_score':1})
    assert scored.status_code==200,scored.text
    standings=client.get(f'/api/tournaments/{tid}/standings').json()
    assert standings[0]['points']==3 and standings[-1]['points']==0
    assert client.post(f'/api/tournaments/{tid}/generate-fixtures',headers=admin).status_code==409
