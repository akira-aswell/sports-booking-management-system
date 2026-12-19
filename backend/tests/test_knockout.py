from datetime import datetime,timedelta,time
from zoneinfo import ZoneInfo

TZ=ZoneInfo('Asia/Ho_Chi_Minh')

def dt(days,hour):
 d=(datetime.now(TZ)+timedelta(days=days)).date()
 return datetime.combine(d,time(hour,0),tzinfo=TZ).isoformat()


def test_knockout_creates_final_and_completes(client,auth,court_payload):
 admin=auth('admin@tests.example.com')
 player=auth('player@tests.example.com')
 court_id=client.post('/api/courts',json=court_payload,headers=auth()).json()['id']
 r=client.post('/api/tournaments',headers=admin,json={'name':'Cúp loại trực tiếp test','sport_id':1,'format':'KNOCKOUT','max_teams':4,
     'starts_at':dt(1,6),'ends_at':dt(15,22)})
 assert r.status_code==201,r.text
 tid=r.json()['id']
 for name in ('A Alpha','B Bravo','C Charlie','D Delta'):
  team=client.post('/api/teams',json={'name':name},headers=player).json()
  reg=client.post(f'/api/tournaments/{tid}/register',headers=player,json={'team_id':team['id']}).json()
  assert client.post(f'/api/tournaments/{tid}/registrations/{reg["id"]}/approve',headers=admin).status_code==200
 m=client.post(f'/api/tournaments/{tid}/generate-fixtures',headers=admin).json()
 assert len(m)==2
 for i,match in enumerate(m):
  mid=match['id']
  assert client.post(f'/api/tournaments/{tid}/matches/{mid}/schedule',headers=admin,json={
     'court_id':court_id,'start_at':dt(5,18+i),'end_at':dt(5,19+i)}).status_code==200
  assert client.post(f'/api/tournaments/{tid}/matches/{mid}/score',headers=admin,json={
     'home_score':3,'away_score':1}).status_code==200
 matches=client.get(f'/api/tournaments/{tid}/matches').json()
 assert len(matches)==3 and matches[-1]['round_number']==2
 assert client.post(f'/api/tournaments/{tid}/matches/{matches[-1]["id"]}/schedule',headers=admin,json={
     'court_id':court_id,'start_at':dt(6,18),'end_at':dt(6,19)}).status_code==200
 assert client.post(f'/api/tournaments/{tid}/matches/{matches[-1]["id"]}/score',headers=admin,json={
     'home_score':1,'away_score':0}).status_code==200
 assert client.get(f'/api/tournaments/{tid}').json()['status']=='COMPLETED'
 assert client.post(f'/api/tournaments/{tid}/matches/{m[0]["id"]}/score',headers=admin,json={
     'home_score':5,'away_score':0}).status_code==409
