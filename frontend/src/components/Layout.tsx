import { Bell, CalendarDays, CircleUserRound, ClipboardList, LayoutDashboard, LogIn, LogOut, MapPin, Menu, ShieldCheck, Trophy, Users, X } from 'lucide-react'
import { useEffect, useState } from 'react'
import { Link, NavLink, Outlet } from 'react-router-dom'
import { request } from '../api'
import { useAuth } from '../auth'

export function Layout() {
 const {user,token,logout}=useAuth()
 const [unread,setUnread] = useState<{account:number; count:number}|null>(null)
 const [refresh,setRefresh] = useState(0)
 const account = user?.id
 useEffect(() => {
   if (!token || !account) {
     setUnread(null)
     return
   }
   let controller: AbortController | undefined
   async function update() {
     controller?.abort()
     controller = new AbortController()
     const {signal} = controller
     try {
       const {count} = await request<{count:number}>('/notifications/unread-count', {signal}, token)
       if (!signal.aborted && account) setUnread({account, count})
     } catch {
       // A transient failure can be retried at the next focus or scheduled refresh.
     }
   }
   update()
   const timer = window.setInterval(update, 30_000)
   window.addEventListener('focus', update)
   return () => {
     controller?.abort()
     window.clearInterval(timer)
     window.removeEventListener('focus', update)
   }
 }, [account,token,refresh])
 const count = unread && unread.account === account ? unread.count : 0
 const badge = count > 0 && <span className="unread-badge" aria-label={`${count} chưa đọc`}>{count>99?'99+':count}</span>
 const [open,setOpen]=useState(false)
 function nav(to:string,label:string,Icon:typeof MapPin){return <NavLink onClick={()=>setOpen(false)} to={to}><Icon size={16}/>{label}</NavLink>}
 return <div className="app-shell"><header className="site-header"><div className="container nav-row"><Link className="brand" to="/" onClick={()=>setOpen(false)}><span className="brand-emblem"><CalendarDays size={21}/></span>Dat<span>Sân</span></Link>
 {user && <Link to="/notifications" className="mobile-bell" aria-label="Thông báo" onClick={()=>setOpen(false)}><Bell size={21}/>{badge}</Link>}
 <button className="hamburger" type="button" aria-label="Mở menu" onClick={()=>setOpen(!open)}>{open?<X/>:<Menu/>}</button>
 <nav className={`nav-links ${open?'show':''}`} aria-label="Điều hướng">
 {nav('/','Tìm sân',MapPin)}{nav('/tournaments','Giải đấu',Trophy)}
 {user&&(user.role==='PLAYER'||user.role==='ADMIN')&&nav('/bookings','Đơn của tôi',ClipboardList)}
 {user&&nav('/teams','Đội của tôi',Users)}
 {(user?.role==='OWNER'||user?.role==='ADMIN')&&<>{nav('/owner','Quản lý sân',LayoutDashboard)}{nav('/owner/bookings','Duyệt đơn',ClipboardList)}</>}
 {(user?.role==='ORGANIZER'||user?.role==='ADMIN')&&nav('/organizer','Tổ chức giải',Trophy)}
 {user?.role==='ADMIN'&&nav('/admin','Admin',ShieldCheck)}
 {user && <NavLink to="/notifications" onClick={()=>setOpen(false)}><Bell size={16}/>Thông báo{badge}</NavLink>}
 <div className="nav-account">{user?<><span className="user-badge"><CircleUserRound size={16}/>{user.full_name}</span><button className="btn btn-ghost btn-small" type="button" onClick={()=>{logout();setOpen(false)}}><LogOut size={15}/>Đăng xuất</button></>:<><Link className="btn btn-ghost btn-small" to="/login" onClick={()=>setOpen(false)}><LogIn size={16}/>Đăng nhập</Link><Link className="btn btn-primary btn-small" to="/register" onClick={()=>setOpen(false)}>Tạo tài khoản</Link></>}</div>
 </nav></div></header>
 <main className="main-content"><Outlet context={{refreshUnread: () => setRefresh(n=>n+1)}}/></main>
 <footer className="site-footer"><div className="container footer-row"><div><strong>DatSân</strong> · Đặt sân và tổ chức giải đấu</div><div>Thanh toán mô phỏng · Không chuyển tiền thật</div></div></footer></div>
}
