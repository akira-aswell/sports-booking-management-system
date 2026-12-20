import { Bell, CalendarDays, CircleUserRound, ClipboardList, LayoutDashboard, LogIn, LogOut, MapPin, Menu, ShieldCheck, Trophy, Users, X } from 'lucide-react'
import { useState } from 'react'
import { Link, NavLink, Outlet } from 'react-router-dom'
import { useAuth } from '../auth'

export function Layout() {
 const {user,logout}=useAuth()
 const [open,setOpen]=useState(false)
 function nav(to:string,label:string,Icon:typeof MapPin){return <NavLink onClick={()=>setOpen(false)} to={to}><Icon size={16}/>{label}</NavLink>}
 return <div className="app-shell"><header className="site-header"><div className="container nav-row"><Link className="brand" to="/" onClick={()=>setOpen(false)}><span className="brand-emblem"><CalendarDays size={21}/></span>Dat<span>Sân</span><small>FULL DEMO</small></Link>
 <button className="hamburger" type="button" aria-label="Mở menu" onClick={()=>setOpen(!open)}>{open?<X/>:<Menu/>}</button>
 <nav className={`nav-links ${open?'show':''}`} aria-label="Điều hướng">
 {nav('/','Tìm sân',MapPin)}{nav('/tournaments','Giải đấu',Trophy)}
 {user&&(user.role==='PLAYER'||user.role==='ADMIN')&&nav('/bookings','Đơn của tôi',ClipboardList)}
 {user&&nav('/teams','Đội của tôi',Users)}
 {user?.role==='OWNER'&&<>{nav('/owner','Quản lý sân',LayoutDashboard)}{nav('/owner/bookings','Duyệt đơn',ClipboardList)}</>}
 {(user?.role==='ORGANIZER'||user?.role==='ADMIN')&&nav('/organizer','Tổ chức giải',Trophy)}
 {user?.role==='ADMIN'&&nav('/admin','Admin',ShieldCheck)}
 {user&&nav('/notifications','Thông báo',Bell)}
 <div className="nav-account">{user?<><span className="user-badge"><CircleUserRound size={16}/>{user.full_name}</span><button className="btn btn-ghost btn-small" type="button" onClick={()=>{logout();setOpen(false)}}><LogOut size={15}/>Đăng xuất</button></>:<><Link className="btn btn-ghost btn-small" to="/login" onClick={()=>setOpen(false)}><LogIn size={16}/>Đăng nhập</Link><Link className="btn btn-primary btn-small" to="/register" onClick={()=>setOpen(false)}>Tạo tài khoản</Link></>}</div>
 </nav></div></header>
 <main className="main-content"><Outlet/></main>
 <footer className="site-footer"><div className="container footer-row"><div><strong>DatSân</strong> · Đặt sân và tổ chức giải đấu</div><div>Phiên bản đầy đủ phục vụ demo học tập · Thanh toán mô phỏng</div></div></footer></div>
}
