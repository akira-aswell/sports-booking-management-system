import { useEffect, useState, type FormEvent } from 'react'
import { CalendarDays, CheckCircle2, MapPin, Plus, RefreshCcw, Trophy, Users } from 'lucide-react'
import { Link, useParams } from 'react-router-dom'
import { dateVietnam, request, toVietnamISO, tomorrowEveningInput, tournamentStatus } from '../api'
import { useAuth } from '../auth'
import type { Court, CourtList, Match, Registration, Standing, Team, Tournament } from '../types'
import { EmptyState, ErrorNotice, Loading } from '../components/Ui'

function tournamentTag(t:Tournament){return <span className={`status-tag ${t.status==='OPEN'?'on':'off'}`}>{tournamentStatus(t.status)}</span>}

export function TournamentsPage(){
 const [items,setItems]=useState<Tournament[]>([])
 const [loading,setLoading]=useState(true)
 const [error,setError]=useState<string|null>(null)
 useEffect(()=>{request<Tournament[]>('/tournaments').then(setItems).catch(e=>setError(e.message)).finally(()=>setLoading(false))},[])
 return <div className="container dashboard-page"><div className="dash-heading"><div><span className="overline">THỂ THAO PHONG TRÀO · CỘNG ĐỒNG</span><h1>Giải đấu đang diễn ra</h1><p>Đăng ký đội, xem lịch thi đấu, kết quả và bảng xếp hạng.</p></div><Trophy size={30}/></div><ErrorNotice message={error}/>{loading?<Loading/>:!items.length?<EmptyState icon={<Trophy size={40}/>} title="Chưa có giải đấu">Hãy đăng nhập tài khoản BTC để tạo giải.</EmptyState>:<div className="tournament-grid">{items.map(t=><Link to={`/tournaments/${t.id}`} className="surface tournament-card" key={t.id}><div className="tournament-icon">🏆</div><div className="tournament-top">{tournamentTag(t)}<span className="overline">{t.sport_name}</span></div><h2>{t.name}</h2><p>{t.description}</p><div className="tournament-facts"><span><CalendarDays size={14}/>{dateVietnam(t.starts_at)}</span><span><MapPin size={14}/>{t.location}</span><span><Users size={14}/>{t.approved_teams}/{t.max_teams} đội được duyệt</span></div><span className="text-link">Xem chi tiết và lịch đấu →</span></Link>)}</div>}</div>
}

export function TournamentDetailPage(){
 const {id}=useParams();const {user,token}=useAuth()
 const [t,setT]=useState<Tournament|null>(null)
 const [registrations,setRegistrations]=useState<Registration[]>([])
 const [matches,setMatches]=useState<Match[]>([])
 const [standings,setStandings]=useState<Standing[]>([])
 const [teams,setTeams]=useState<Team[]>([])
 const [courts,setCourts]=useState<Court[]>([])
 const [teamId,setTeamId]=useState(0)
 const [plans,setPlans]=useState<Record<number,{court_id:number;start_at:string;end_at:string}>>({})
 const [scores,setScores]=useState<Record<number,{home_score:number;away_score:number}>>({})
 const [error,setError]=useState<string|null>(null)
 const [success,setSuccess]=useState('')
 const [loading,setLoading]=useState(true)
 const [busy,setBusy]=useState(false)
 const [version,setVersion]=useState(0)
 const manager=user&&(user.role==='ADMIN'||(user.role==='ORGANIZER'&&t?.organizer_id===user.id))
 useEffect(()=>{if(!id)return;let live=true;setLoading(true);Promise.all([
    request<Tournament>(`/tournaments/${id}`),request<Registration[]>(`/tournaments/${id}/registrations`),
    request<Match[]>(`/tournaments/${id}/matches`),request<Standing[]>(`/tournaments/${id}/standings`),
    request<CourtList>('/courts?limit=100'),
    token?request<Team[]>('/teams',{},token):Promise.resolve([] as Team[])
  ]).then(([t0,r,m,s,c,teams0])=>{if(!live)return;setT(t0);setRegistrations(r);setMatches(m);setStandings(s);setCourts(c.items);setTeams(teams0);if(teams0.length)setTeamId(teams0[0].id)}).catch(e=>{if(live)setError(e.message)}).finally(()=>{if(live)setLoading(false)});return()=>{live=false}},[id,token,version])
 async function command(path:string,body?:object){setBusy(true);setError(null);setSuccess('');try{await request(path,{method:'POST',...(body?{body:JSON.stringify(body)}:{})},token);setSuccess('Cập nhật thành công!');setVersion(v=>v+1)}catch(e){setError(e instanceof Error?e.message:'Không thể thực hiện')}finally{setBusy(false)}}
 async function changeStatus(status:string){setBusy(true);setError(null);try{await request(`/tournaments/${id}/status`,{method:'PATCH',body:JSON.stringify({status})},token);setVersion(v=>v+1)}catch(e){setError(e instanceof Error?e.message:'Không thể đổi trạng thái')}finally{setBusy(false)}}
 if(loading&&!t)return <div className="container page-space"><Loading/></div>
 if(!t)return <div className="container page-space"><ErrorNotice message={error}/><Link to="/tournaments">Về danh sách giải</Link></div>
 const allowedCourts=courts.filter(c=>c.sport_id===t.sport_id)
 return <div className="container dashboard-page"><Link className="back-link" to="/tournaments">← Tất cả giải đấu</Link>
 <div className="dash-heading"><div><span className="overline">CHI TIẾT GIẢI ĐẤU</span><h1>{t.name}</h1><p>{t.description}</p></div>{tournamentTag(t)}</div>
 <div className="surface tournament-summary"><span><Trophy size={18}/>{t.sport_name} · {t.format==='ROUND_ROBIN'?'Vòng tròn':'Loại trực tiếp'}</span><span><CalendarDays size={18}/>{dateVietnam(t.starts_at)} – {dateVietnam(t.ends_at)}</span><span><Users size={18}/>{t.approved_teams}/{t.max_teams} đội</span><span><MapPin size={18}/>{t.location}</span></div>
 <ErrorNotice message={error}/>{success&&<div className="success-notice"><CheckCircle2 size={16}/>{success}</div>}
 <div className="tournament-columns"><section className="surface"><h2>Đăng ký đội tham gia</h2><p className="muted-text">BTC: {t.organizer_name}. Chỉ đội trưởng được đăng ký đội của mình.</p>
 {t.status==='OPEN'&&(user?teams.length?<form className="inline-form" onSubmit={(e:FormEvent)=>{e.preventDefault();command(`/tournaments/${id}/register`,{team_id:teamId})}}><select aria-label="Đội đăng ký" value={teamId} onChange={e=>setTeamId(Number(e.target.value))}>{teams.map(team=><option key={team.id} value={team.id}>{team.name}</option>)}</select><button className="btn btn-primary btn-small" disabled={busy}>Đăng ký</button></form>:<p>Bạn chưa có đội. <Link to="/teams">Tạo đội tại đây</Link>.</p>:<p><Link to="/login">Đăng nhập</Link> để đăng ký giải.</p>)}
 <div className="registration-list">{!registrations.length?<p className="muted-text">Chưa có đội đăng ký.</p>:registrations.map(r=><div className="registration-row" key={r.id}><strong>{r.team_name}</strong><span className={`status-tag ${r.status==='APPROVED'?'on':'off'}`}>{r.status==='APPROVED'?'Đã duyệt':r.status==='PENDING'?'Chờ duyệt':'Từ chối'}</span>{manager&&r.status==='PENDING'&&<><button className="btn btn-primary btn-small" disabled={busy} onClick={()=>command(`/tournaments/${id}/registrations/${r.id}/approve`)}>Duyệt</button><button className="btn btn-outline btn-small" disabled={busy} onClick={()=>command(`/tournaments/${id}/registrations/${r.id}/reject`)}>Từ chối</button></>}</div>)}</div>
 {manager&&<div className="organizer-tools"><h3>Điều hành giải</h3><div className="action-row">{t.status==='OPEN'&&<button className="btn btn-primary btn-small" disabled={busy||t.approved_teams<2} onClick={()=>command(`/tournaments/${id}/generate-fixtures`)}><Plus size={14}/>Sinh lịch thi đấu</button>}{t.status==='IN_PROGRESS'&&<button className="btn btn-outline btn-small" onClick={()=>changeStatus('COMPLETED')} disabled={busy||matches.some(m=>m.status!=='FINISHED')}>Kết thúc giải</button>}{t.status!=='CANCELLED'&&t.status!=='COMPLETED'&&<button className="btn btn-ghost btn-small" onClick={()=>window.confirm('Hủy giải và giải phóng lịch sân?')&&changeStatus('CANCELLED')}>Hủy giải</button>}</div><p className="muted-text">Tạo trận một lần sau khi đã duyệt đủ đội. Sau đó phân sân và cập nhật tỷ số.</p></div>}
 </section><section className="surface"><h2>Bảng xếp hạng</h2>{t.format==='KNOCKOUT'&&<p className="muted-text">Giải loại trực tiếp: bảng điểm chỉ mang tính tham khảo, xem sơ đồ trận để biết đội đi tiếp.</p>}
 {standings.length?<div className="table-scroll"><table className="data-table"><thead><tr><th>Đội</th><th>Tr</th><th>T</th><th>H</th><th>B</th><th>HS</th><th>Điểm</th></tr></thead><tbody>{standings.map((row,i)=><tr key={row.team_id}><td><strong>{i+1}. {row.team_name}</strong></td><td>{row.played}</td><td>{row.won}</td><td>{row.drawn}</td><td>{row.lost}</td><td>{row.goal_difference}</td><td><strong>{row.points}</strong></td></tr>)}</tbody></table></div>:<p className="muted-text">Bảng điểm xuất hiện khi có đội được duyệt.</p>}</section></div>
 <section className="surface match-section"><div className="card-heading"><div><h2>Trận đấu và lịch phân sân</h2><p>Khung giờ trận đấu được kiểm tra trùng với đơn đặt sân.</p></div><button className="btn btn-outline btn-small" onClick={()=>setVersion(v=>v+1)}><RefreshCcw size={14}/>Làm mới</button></div>
 {matches.length===0?<EmptyState icon={<CalendarDays size={36}/>} title="Chưa xếp cặp đấu">BTC sẽ sinh trận khi đủ đội được duyệt.</EmptyState>:<div className="match-grid">{matches.map(m=>{
   const form=plans[m.id]||{court_id:allowedCourts[0]?.id||0,start_at:tomorrowEveningInput(),end_at:tomorrowEveningInput().replace('18:00','19:00')}
   const scr=scores[m.id]||{home_score:m.home_score||0,away_score:m.away_score||0}
   return <article className="match-card" key={m.id}><div className="match-meta"><span>VÒNG {m.round_number} · TRẬN #{m.id}</span><span className={`status-tag ${m.status==='FINISHED'?'on':'off'}`}>{m.status==='FINISHED'?'Đã có tỷ số':m.status==='SCHEDULED'?'Đã phân sân':m.status==='PLANNED'?'Chưa phân sân':m.status}</span></div><div className="match-teams"><strong>{m.home_team_name}</strong><span>{m.home_score!=null?`${m.home_score} : ${m.away_score}`:'VS'}</span><strong>{m.away_team_name}</strong></div><p className="match-time">{m.start_at?`${dateVietnam(m.start_at)} · ${m.court_name||''}`:'Chưa có lịch và sân thi đấu'}</p>
   {manager&&m.status!=='FINISHED'&&<div className="match-manager"><div className="schedule-fields"><label className="field"><span>Chọn sân</span><select value={form.court_id} onChange={e=>setPlans(p=>({...p,[m.id]:{...form,court_id:Number(e.target.value)}}))}>{allowedCourts.map(c=><option key={c.id} value={c.id}>{c.name}</option>)}</select></label><label className="field"><span>Bắt đầu</span><input type="datetime-local" value={form.start_at} onChange={e=>setPlans(p=>({...p,[m.id]:{...form,start_at:e.target.value}}))}/></label><label className="field"><span>Kết thúc</span><input type="datetime-local" value={form.end_at} onChange={e=>setPlans(p=>({...p,[m.id]:{...form,end_at:e.target.value}}))}/></label></div><button className="btn btn-outline btn-small" disabled={busy||!allowedCourts.length} onClick={()=>command(`/tournaments/${id}/matches/${m.id}/schedule`,{court_id:form.court_id,start_at:toVietnamISO(form.start_at),end_at:toVietnamISO(form.end_at)})}>Lưu lịch / sân</button>{m.status==='SCHEDULED'&&<div className="score-form"><label>Tỷ số</label><input type="number" aria-label="Tỷ số đội nhà" min={0} max={99} value={scr.home_score} onChange={e=>setScores(p=>({...p,[m.id]:{...scr,home_score:Number(e.target.value)}}))}/><span>:</span><input type="number" aria-label="Tỷ số đội khách" min={0} max={99} value={scr.away_score} onChange={e=>setScores(p=>({...p,[m.id]:{...scr,away_score:Number(e.target.value)}}))}/><button className="btn btn-primary btn-small" disabled={busy} onClick={()=>command(`/tournaments/${id}/matches/${m.id}/score`,scr)}>Lưu tỷ số</button></div>}</div>}
   </article>})}</div>}
 </section></div>
}
