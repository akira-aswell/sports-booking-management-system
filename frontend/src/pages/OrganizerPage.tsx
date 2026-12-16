import { useEffect, useState, type FormEvent } from 'react'
import { Plus, Trophy } from 'lucide-react'
import { Link } from 'react-router-dom'
import { request, toVietnamISO, tomorrowVietnam, tournamentStatus } from '../api'
import { useAuth } from '../auth'
import type { Sport, Tournament } from '../types'
import { ErrorNotice, Loading } from '../components/Ui'

export function OrganizerPage(){
 const {token,user}=useAuth()
 const [sports,setSports]=useState<Sport[]>([])
 const [tournaments,setTournaments]=useState<Tournament[]>([])
 const [name,setName]=useState('');const [sportId,setSportId]=useState(0)
 const [description,setDescription]=useState('');const [format,setFormat]=useState<'ROUND_ROBIN'|'KNOCKOUT'>('ROUND_ROBIN')
 const [maxTeams,setMaxTeams]=useState(8);const [location,setLocation]=useState('Hà Nội')
 const [startsAt,setStartsAt]=useState(`${tomorrowVietnam()}T06:00`)
 const [endsAt,setEndsAt]=useState(`${tomorrowVietnam()}T22:00`)
 const [error,setError]=useState<string|null>(null);const [busy,setBusy]=useState(false);const [loading,setLoading]=useState(true)
 async function reload(){try{const [ss,tt]=await Promise.all([request<Sport[]>('/sports'),request<Tournament[]>('/tournaments')]);setSports(ss);setTournaments(tt);if(ss.length)setSportId(s=>s||ss[0].id)}catch(e){setError(e instanceof Error?e.message:'Lỗi tải dữ liệu')}finally{setLoading(false)}}
 useEffect(()=>{reload()},[])
 async function create(e:FormEvent){e.preventDefault();setBusy(true);setError(null)
 try{await request('/tournaments',{method:'POST',body:JSON.stringify({name,description,sport_id:sportId,format,max_teams:maxTeams,starts_at:toVietnamISO(startsAt),ends_at:toVietnamISO(endsAt),location})},token);setName('');await reload()}
 catch(e){setError(e instanceof Error?e.message:'Không tạo được giải đấu')}finally{setBusy(false)}}
 const owned=tournaments.filter(t=>user?.role==='ADMIN'||t.organizer_id===user?.id)
 return <div className="container dashboard-page"><div className="dash-heading"><div><span className="overline">BAN TỔ CHỨC GIẢI ĐẤU</span><h1>Quản lý giải thể thao</h1><p>Tạo giải, xét duyệt đội, sinh lịch thi đấu và tổng hợp điểm.</p></div><Trophy size={30}/></div><ErrorNotice message={error}/><div className="dashboard-columns"><form onSubmit={create} className="surface"><h2><Plus size={18}/>Tạo giải đấu</h2><label className="field"><span>Tên giải</span><input required minLength={4} value={name} onChange={e=>setName(e.target.value)} placeholder="Ví dụ: Cúp bóng đá sinh viên"/></label><label className="field"><span>Môn thể thao</span><select value={sportId} onChange={e=>setSportId(Number(e.target.value))}>{sports.filter(s=>s.active).map(s=><option key={s.id} value={s.id}>{s.name}</option>)}</select></label><label className="field"><span>Thể thức</span><select value={format} onChange={e=>setFormat(e.target.value as 'ROUND_ROBIN'|'KNOCKOUT')}><option value="ROUND_ROBIN">Vòng tròn 1 lượt</option><option value="KNOCKOUT">Loại trực tiếp (2/4/8/16/32 đội)</option></select></label><label className="field"><span>Số đội tối đa</span><input type="number" min={2} max={32} value={maxTeams} onChange={e=>setMaxTeams(Number(e.target.value))}/></label><label className="field"><span>Bắt đầu (VN)</span><input type="datetime-local" required value={startsAt} onChange={e=>setStartsAt(e.target.value)}/></label><label className="field"><span>Kết thúc (VN)</span><input type="datetime-local" required value={endsAt} onChange={e=>setEndsAt(e.target.value)}/></label><label className="field"><span>Địa điểm</span><input required value={location} onChange={e=>setLocation(e.target.value)}/></label><label className="field"><span>Mô tả</span><textarea rows={3} maxLength={2000} value={description} onChange={e=>setDescription(e.target.value)} placeholder="Luật thi đấu, đối tượng tham dự..."/></label><button className="btn btn-primary full-btn" disabled={busy||!sportId}>Tạo giải đấu</button></form>
 <div className="team-collection"><div className="surface"><h2>Giải của tôi ({owned.length})</h2>{loading?<Loading/>:owned.length?owned.map(t=><Link className="organizer-tournament-row" to={`/tournaments/${t.id}`} key={t.id}><div><strong>{t.name}</strong><p>{t.sport_name} · {t.approved_teams}/{t.max_teams} đội</p></div><span className={`status-tag ${t.status==='OPEN'?'on':'off'}`}>{tournamentStatus(t.status)}</span></Link>):<p>Bạn chưa tạo giải đấu. Hãy sử dụng form bên trái.</p>}</div><div className="surface"><h2>Quy trình tổ chức</h2><p className="muted-text">1. Tạo giải và mở nhận đội.</p><p className="muted-text">2. Duyệt các đội đăng ký.</p><p className="muted-text">3. Sinh cặp đấu và chọn sân, giờ cho từng trận.</p><p className="muted-text">4. Nhập tỷ số, theo dõi bảng xếp hạng.</p></div></div></div></div>
}
