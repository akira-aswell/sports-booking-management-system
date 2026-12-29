import { useEffect, useState, type FormEvent } from 'react'
import { BadgeCheck, Edit3, Plus, RefreshCcw, ShieldCheck, Users } from 'lucide-react'
import { money, request } from '../api'
import { useAuth } from '../auth'
import type { AdminOverview, AdminUser, Sport } from '../types'
import { ErrorNotice, Loading } from '../components/Ui'

export function AdminPage(){
 const {token,user}=useAuth()
 const [sports,setSports]=useState<Sport[]>([])
 const [stats,setStats]=useState<AdminOverview|null>(null)
 const [users,setUsers]=useState<AdminUser[]>([])
 const [editId,setEditId]=useState<number|null>(null);const [name,setName]=useState('')
 const [error,setError]=useState<string|null>(null);const [success,setSuccess]=useState('')
 const [loading,setLoading]=useState(true);const [busy,setBusy]=useState(false)
 const [refresh,setRefresh]=useState(0)
 useEffect(()=>{Promise.all([request<Sport[]>('/sports/admin',{},token),request<AdminOverview>('/admin/overview',{},token),request<AdminUser[]>('/admin/users',{},token)]).then(([s,st,u])=>{setSports(s);setStats(st);setUsers(u)}).catch(e=>setError(e.message)).finally(()=>setLoading(false))},[token,refresh])
 async function save(e:FormEvent){e.preventDefault();setBusy(true);setError(null);setSuccess('');try{
   if (name.trim().length < 2) throw new Error('Tên môn cần từ 2 đến 100 ký tự.')
   await request(editId?`/sports/${editId}`:'/sports',{method:editId?'PATCH':'POST',body:JSON.stringify({name:name.trim()})},token)
   setEditId(null);setName('');setSuccess('Đã lưu danh mục môn thể thao.');setRefresh(v=>v+1)
 }catch(e){setError(e instanceof Error?e.message:'Không thể lưu')}finally{setBusy(false)}}
 async function removeSport(s:Sport) {
   if (!window.confirm(`Xóa môn “${s.name}”? Chỉ có thể xóa môn chưa được sử dụng.`)) return
   setError(null); setSuccess(''); setBusy(true)
   try {
     await request(`/sports/${s.id}`, {method:'DELETE'}, token)
     if (editId === s.id) { setEditId(null); setName('') }
     setSports(rows => rows.filter(row => row.id !== s.id))
     setSuccess('Đã xóa môn thể thao.')
   } catch (e) {
     setError(e instanceof Error ? e.message : 'Không thể xóa môn.')
   } finally { setBusy(false) }
 }
 async function sportActive(s:Sport){setError(null);setSuccess('');try{await request(`/sports/${s.id}`,{method:'PATCH',body:JSON.stringify({active:!s.active})},token);setRefresh(v=>v+1)}catch(e){setError(e instanceof Error?e.message:'Không thể cập nhật')}}
 async function userActive(u:AdminUser){if(u.id===user?.id)return;try{await request(`/admin/users/${u.id}/active`,{method:'PATCH',body:JSON.stringify({active:!u.active})},token);setRefresh(v=>v+1)}catch(e){setError(e instanceof Error?e.message:'Không thể cập nhật')}}
 return <div className="container dashboard-page"><div className="dash-heading"><div><span className="overline">HỆ THỐNG · QUẢN TRỊ VIÊN</span><h1>Admin Dashboard</h1><p>Tổng quan hoạt động, danh mục thể thao, quản lý tài khoản.</p></div><span className="pill"><ShieldCheck size={16}/>ADMIN</span></div>
 <ErrorNotice message={error}/>{success&&<div className="success-notice"><BadgeCheck size={16}/>{success}</div>}
 {loading?<Loading/>:<><div className="stats-grid">{[
  ['Người dùng',stats?.users||0],['Sân thể thao',stats?.courts||0],['Đơn đặt sân',stats?.bookings||0],['Đã duyệt',stats?.confirmed_bookings||0],['Giải đấu',stats?.tournaments||0],['Trận đấu',stats?.matches||0]
 ].map(([label,value])=><div key={label} className="stat-card"><span>{label}</span><strong>{value}</strong></div>)}</div>
 <div className="surface"><h2>Số tiền xác nhận trong hệ thống demo: {money(stats?.demo_paid_amount||0)}</h2><p className="muted-text"><strong>Không phải doanh thu thực tế.</strong> Đây chỉ là tổng các giao dịch giả lập đã được chủ sân xác nhận.</p></div>
 <div className="admin-layout" style={{marginTop:24}}><form className="surface admin-sidebar" onSubmit={save}><h2>{editId?'Sửa môn thể thao':'Thêm môn thể thao'}</h2><label className="field"><span>Tên môn</span><input required minLength={2} maxLength={100} value={name} onChange={e=>setName(e.target.value)} placeholder="Ví dụ: Bóng chuyền"/></label><button className="btn btn-primary full-btn" disabled={busy}><Plus size={16}/>{editId?'Lưu thay đổi':'Thêm môn thể thao'}</button>{editId&&<button type="button" className="btn btn-ghost full-btn" onClick={()=>{setEditId(null);setName('')}}>Hủy sửa</button>}</form>
 <div className="surface"><h2>Danh mục môn thể thao ({sports.length})</h2><div className="sport-list">{sports.map(s=><div className="sport-row" key={s.id}><div><strong>{s.name}</strong><small>Mã: {s.id}</small></div><span className={`status-tag ${s.active?'on':'off'}`}>{s.active?'Đang hoạt động':'Đã khóa'}</span><button className="btn btn-outline btn-small" onClick={()=>{setEditId(s.id);setName(s.name)}}><Edit3 size={14}/>Sửa</button><button className="btn btn-ghost btn-small" onClick={()=>sportActive(s)}>{s.active?'Khóa':'Mở khóa'}</button>
   <button className="btn btn-outline btn-small" disabled={busy} onClick={()=>removeSport(s)}>Xóa</button></div>)}</div></div></div>
 <section className="surface admin-users"><div className="card-heading"><h2><Users size={19}/>Quản lý người dùng ({users.length})</h2><button className="btn btn-outline btn-small" onClick={()=>setRefresh(v=>v+1)}><RefreshCcw size={14}/>Làm mới</button></div><div className="table-scroll"><table className="data-table"><thead><tr><th>ID</th><th>Họ tên</th><th>Email</th><th>Vai trò</th><th>Trạng thái</th><th>Thao tác</th></tr></thead><tbody>{users.map(u=><tr key={u.id}><td>#{u.id}</td><td>{u.full_name}</td><td>{u.email}</td><td>{u.role}</td><td><span className={`status-tag ${u.active?'on':'off'}`}>{u.active?'Đang hoạt động':'Đã khóa'}</span></td><td><button className="btn btn-outline btn-small" disabled={u.id===user?.id} onClick={()=>userActive(u)}>{u.active?'Khóa':'Mở khóa'}</button></td></tr>)}</tbody></table></div></section></>}
 </div>
}
