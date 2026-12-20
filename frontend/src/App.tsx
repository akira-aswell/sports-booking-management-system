import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import { AuthProvider } from './auth'
import { Layout } from './components/Layout'
import { RequireRole } from './components/Ui'
import { AdminPage } from './pages/AdminPage'
import { AuthPage } from './pages/AuthPages'
import { BookingsPage } from './pages/BookingsPage'
import { CourtPage } from './pages/CourtPage'
import { NotificationsPage } from './pages/NotificationsPage'
import { OrganizerPage } from './pages/OrganizerPage'
import { OwnerPage } from './pages/OwnerPage'
import { SearchPage } from './pages/SearchPage'
import { TeamsPage } from './pages/TeamsPage'
import { TournamentsPage, TournamentDetailPage } from './pages/TournamentsPage'

export function App(){return <BrowserRouter><AuthProvider><Routes><Route element={<Layout/>}>
 <Route path="/" element={<SearchPage/>}/><Route path="/courts/:id" element={<CourtPage/>}/>
 <Route path="/tournaments" element={<TournamentsPage/>}/><Route path="/tournaments/:id" element={<TournamentDetailPage/>}/>
 <Route path="/login" element={<AuthPage mode="login"/>}/><Route path="/register" element={<AuthPage mode="register"/>}/>
 <Route path="/bookings" element={<RequireRole roles={['PLAYER','ADMIN']}><BookingsPage/></RequireRole>}/>
 <Route path="/teams" element={<RequireRole roles={['PLAYER','OWNER','ORGANIZER','ADMIN']}><TeamsPage/></RequireRole>}/>
 <Route path="/notifications" element={<RequireRole roles={['PLAYER','OWNER','ORGANIZER','ADMIN']}><NotificationsPage/></RequireRole>}/>
 <Route path="/owner" element={<RequireRole roles={['OWNER','ADMIN']}><OwnerPage/></RequireRole>}/>
 <Route path="/owner/bookings" element={<RequireRole roles={['OWNER','ADMIN']}><BookingsPage mode="owner"/></RequireRole>}/>
 <Route path="/organizer" element={<RequireRole roles={['ORGANIZER','ADMIN']}><OrganizerPage/></RequireRole>}/>
 <Route path="/admin" element={<RequireRole roles={['ADMIN']}><AdminPage/></RequireRole>}/>
 <Route path="*" element={<Navigate to="/" replace/>}/>
 </Route></Routes></AuthProvider></BrowserRouter>}
