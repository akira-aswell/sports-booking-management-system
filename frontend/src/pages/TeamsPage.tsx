import { useEffect, useState, type FormEvent } from 'react'
import { Plus, ShieldCheck, Trash2, Users } from 'lucide-react'
import { request } from '../api'
import { useAuth } from '../auth'
import type { Team } from '../types'
import { EmptyState, ErrorNotice, Loading } from '../components/Ui'

export function TeamsPage(){
 const {token}=useAuth()
 const [teams,setTeams]=useState<Team[]>([])
 const [name,setName]=useState('');const [description,setDescription]=useState('')
 const [member,setMember]=useState<Record<number,string>>({})
 const [errors,setErrors]=useState<string|null>(null);const [busy,setBusy]=useState(false);const [loading,setLoading]=useState(true)
 async function reload(){try{const t=await request<Team[]>('/teams',{},token);setTeams(t);setErrors(null)}catch(e){setErrors(e instanceof Error?e.message:'Lỗi tải đội')}finally{setLoading(false)}}
 useEffect(()=>{reload()},[token])
 async function create(e:FormEvent){e.preventDefault();setBusy(true);try{await request('/teams',{method:'POST',body:JSON.stringify({name,description})},token);setName('');setDescription('');await reload()}catch(e){setErrors(e instanceof Error?e.message:'Lỗi tạo đội')}finally{setBusy(false)}}
 async function addMember(teamId:number){if(!member[teamId]?.trim())return;setBusy(true);try{await request(`/teams/${teamId}/members`,{method:'POST',body:JSON.stringify({name:member[teamId]})},token);setMember(p=>({...p,[teamId]:''}));await reload()}catch(e){setErrors(e instanceof Error?e.message:'Không thêm được thành viên')}finally{setBusy(false)}}
 async function removeMember(teamId:number,memberId:number){if(!window.confirm('Xóa thành viên khỏi đội?'))return;try{await request(`/teams/${teamId}/members/${memberId}`,{method:'DELETE'},token);await reload()}catch(e){setErrors(e instanceof Error?e.message:'Không xóa được')}}
 return <div className="container dashboard-page"><div className="dash-heading"><div><span className="overline">ĐỘI BÓNG & THÀNH VIÊN</span><h1>Đội của tôi</h1><p>Tạo đội, quản lý thành viên và đăng ký tham gia các giải thể thao.</p></div><Users size={30}/></div><ErrorNotice message={errors}/>
 <div className="dashboard-columns"><form className="surface" onSubmit={create}><h2><Plus size={19}/>Tạo đội mới</h2><label className="field"><span>Tên đội</span><input required minLength={3} maxLength={150} value={name} onChange={e=>setName(e.target.value)} placeholder="Ví dụ: FC Bách Khoa"/></label><label className="field"><span>Giới thiệu đội</span><textarea maxLength={500} rows={3} value={description} onChange={e=>setDescription(e.target.value)} placeholder="Đội giao hữu cuối tuần..."/></label><button className="btn btn-primary full-btn" disabled={busy}>Tạo đội</button><p className="muted-text">Đội trưởng là tài khoản tạo đội. Tài khoản được phép đăng ký nhiều giải.</p></form>
 <div className="team-collection">{loading?<Loading/>:!teams.length?<EmptyState icon={<Users size={38}/>} title="Bạn chưa có đội">Tạo đội để đăng ký giải đấu.</EmptyState>:teams.map(t=><article className="surface" key={t.id}><div className="card-heading"><div><span className="overline">TEAM #{t.id}</span><h3>{t.name}</h3><p>{t.description||'Đội thể thao phong trào'}</p></div><span className="pill"><ShieldCheck size={14}/>Đội trưởng</span></div>
 <h4>Danh sách thành viên ({t.members.length})</h4><div className="team-members">{t.members.map(m=><div key={m.id}><span>{m.jersey_number!=null?`#${m.jersey_number} · `:''}{m.name}</span><button title="Xóa thành viên" type="button" className="icon-button" onClick={()=>removeMember(t.id,m.id)}><Trash2 size={14}/></button></div>)}</div><form className="inline-form" onSubmit={e=>{e.preventDefault();addMember(t.id)}}><input aria-label="Tên thành viên" minLength={2} required value={member[t.id]||''} onChange={e=>setMember(p=>({...p,[t.id]:e.target.value}))} placeholder="Thêm tên thành viên..."/><button className="btn btn-outline btn-small" disabled={busy}><Plus size={14}/>Thêm</button></form></article>)}</div></div>
 </div>
}
