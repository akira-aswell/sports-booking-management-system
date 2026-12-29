import { useEffect, useState, type FormEvent } from 'react'
import { Link } from 'react-router-dom'
import { CalendarDays, Copy, CreditCard, RefreshCcw, ShieldCheck, XCircle } from 'lucide-react'
import { bookingStatus, dateVietnam, localVietnamInput, money, paymentStatus, request, toVietnamISO } from '../api'
import { useAuth } from '../auth'
import type { Booking } from '../types'
import { EmptyState, ErrorNotice, Loading } from '../components/Ui'

export function BookingCard({ booking: b, role = 'player', afterChange }: { booking: Booking; role?: 'player' | 'owner'; afterChange: () => void }) {
  const { token } = useAuth()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState<string|null>(null)
  const [edit, setEdit] = useState(false)
  const [copyMessage, setCopyMessage] = useState('')
  async function copyReference() {
    try {
      await navigator.clipboard.writeText(b.payment_reference)
      setCopyMessage('Đã sao chép mã')
    } catch {
      setCopyMessage('Hãy chọn mã và sao chép thủ công.')
    }
  }
  const [start, setStart] = useState(localVietnamInput(b.start_at))
  const [end, setEnd] = useState(localVietnamInput(b.end_at))
  async function action(name: string, body?: object) {
    if ((name === 'cancel' || name === 'reject') && !window.confirm(`Bạn chắc chắn muốn ${name==='cancel'?'hủy':'từ chối'} đơn #${b.id}?`)) return
    setError(null);setBusy(true)
    try { await request(`/bookings/${b.id}/${name}`, {method:'POST', ...(body?{body:JSON.stringify(body)}:{})},token);setEdit(false);afterChange() }
    catch(e) { setError(e instanceof Error?e.message:'Không thể cập nhật đơn') }
    finally { setBusy(false) }
  }
  const [now, setNow] = useState(Date.now)
  useEffect(() => {
    const remaining = Date.parse(b.start_at) - now
    if (remaining <= 0) return
    const timer = window.setTimeout(() => setNow(Date.now()), Math.min(remaining, 2_147_483_647))
    return () => window.clearTimeout(timer)
  }, [b.start_at, now])
  const canAct = b.status === 'PENDING' || b.status === 'CONFIRMED'
  const canCancel = canAct && (role === 'player' || b.status === 'CONFIRMED') && Date.parse(b.start_at) > now
  return <article className="surface booking-card">
    <div className="booking-card-top"><div><span className="overline">ĐƠN #{b.id}</span><h3><Link to={`/courts/${b.court_id}`}>{b.court_name}</Link></h3><p>{role==='owner'?`Người đặt: ${b.player_name}`:'Đơn đặt sân của bạn'}</p></div>
      <span className={`status-tag ${b.status==='CONFIRMED'?'on':'off'}`}>{bookingStatus(b.status)}</span></div>
    {role==='owner' && <p className="subtle">Ngày tạo đơn {dateVietnam(b.created_at)}</p>}
    <div className="booking-card-metrics"><span><CalendarDays size={15}/>{dateVietnam(b.start_at)} – {new Date(b.end_at).toLocaleTimeString('vi-VN',{timeZone:'Asia/Ho_Chi_Minh',hour:'2-digit',minute:'2-digit'})}</span><strong>{money(b.total_amount)}</strong></div>
    <p className="payment-label"><CreditCard size={14}/>{paymentStatus(b.payment_status)} · Thanh toán mô phỏng, không chuyển tiền thật</p>
    {b.payment_reference && <div className="transfer-reference">
      <span>Mã chuyển khoản</span>
      <code>{b.payment_reference}</code>
      <button type="button" className="btn btn-outline btn-small" onClick={copyReference}><Copy size={14}/>Sao chép</button>
      <small role="status">{copyMessage}</small>
    </div>}
    {b.note&&<p className="booking-note">Ghi chú: {b.note}</p>}
    <ErrorNotice message={error}/>
    <div className="action-row">
      {role==='owner'&&b.status==='PENDING'&&<><button className="btn btn-primary btn-small" disabled={busy} onClick={()=>action('approve')}><ShieldCheck size={14}/>Duyệt</button><button className="btn btn-outline btn-small" disabled={busy} onClick={()=>action('reject')}><XCircle size={14}/>Từ chối</button></>}
      {role==='owner'&&b.status==='CONFIRMED'&&b.payment_status==='SUBMITTED'&&<button className="btn btn-primary btn-small" disabled={busy} onClick={()=>action('payment-confirm')}>Xác nhận đã nhận tiền (demo)</button>}
      {role==='player'&&canAct&&b.payment_status==='UNPAID'&&<button className="btn btn-outline btn-small" disabled={busy} onClick={()=>setEdit(!edit)}><RefreshCcw size={14}/>Đổi lịch</button>}
      {role==='player' && b.status==='CONFIRMED' && b.payment_status==='UNPAID' &&
        <button className="btn btn-primary btn-small" disabled={busy} onClick={()=>action('payment-submit')}>Gửi xác nhận mô phỏng</button>}
      {canCancel&&<button className="btn btn-ghost btn-small" disabled={busy} onClick={()=>action('cancel')}><XCircle size={14}/>Hủy đơn</button>}
    </div>
    {edit&&<form className="edit-booking-grid" onSubmit={(e:FormEvent)=>{e.preventDefault();action('reschedule',{start_at:toVietnamISO(start),end_at:toVietnamISO(end)})}}>
      <label className="field"><span>Bắt đầu mới (giờ Việt Nam)</span><input type="datetime-local" required value={start} onChange={e=>setStart(e.target.value)}/></label>
      <label className="field"><span>Kết thúc mới (giờ Việt Nam)</span><input type="datetime-local" required value={end} onChange={e=>setEnd(e.target.value)}/></label>
      <button className="btn btn-primary btn-small" disabled={busy}>Gửi yêu cầu đổi lịch</button>
    </form>}
  </article>
}

const tabs = {
  PENDING: 'Cần duyệt', CONFIRMED: 'Đã duyệt', SUBMITTED: 'Chờ xác nhận thanh toán',
  CANCELLED: 'Đã hủy', REJECTED: 'Đã từ chối', ALL: 'Tất cả'
}
type Tab = keyof typeof tabs
type Counts = Record<Tab, number>
const pageSize = 20

export function BookingsPage({ mode='player' }: { mode?:'player'|'owner' }) {
  const { token } = useAuth()
  const owner = mode === 'owner'
  const [items, setItems] = useState<Booking[]>([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string|null>(null)
  const [version, setVersion] = useState(0)
  const [tab, setTab] = useState<Tab>('PENDING')
  const [sort, setSort] = useState('start_asc')
  const [page, setPage] = useState(0)
  const [counts, setCounts] = useState<Counts|null>(null)
  const pages = counts ? Math.ceil(counts[tab] / pageSize) : 0
  const refresh = () => setVersion(v => v+1)

  useEffect(() => {
    let live = true
    setLoading(true)
    setError(null)
    const url = owner
      ? `/bookings?scope=owner&tab=${tab}&sort=${sort}&limit=${pageSize}&offset=${page * pageSize}`
      : '/bookings?scope=mine'
    Promise.all([
      request<Booking[]>(url, {}, token),
      owner ? request<Counts>('/bookings/owner-counts', {}, token) : null
    ]).then(([rows, totals]) => {
      if (!live) return
      setCounts(totals)
      setItems(rows)
      if (totals && page > 0 && rows.length === 0) setPage(page - 1)
    }).catch(e => { if (live) setError(e.message) })
      .finally(() => { if (live) setLoading(false) })
    return () => { live = false }
  }, [token, owner, version, tab, sort, page])

  return <div className="container dashboard-page">
    <div className="dash-heading">
      <div><span className="overline">{owner?'CHỦ SÂN':'NGƯỜI CHƠI'} · QUẢN LÝ LỊCH</span>
        <h1>{owner?'Duyệt đơn đặt sân':'Đơn đặt sân của tôi'}</h1>
        <p>{owner?'Duyệt đơn đặt sân và xác minh thanh toán mô phỏng.':'Theo dõi, đổi lịch, hủy và gửi xác nhận thanh toán mô phỏng.'}</p>
      </div>
      <button className="btn btn-outline" onClick={refresh}><RefreshCcw size={16}/>Làm mới</button>
    </div>
    {owner && <div className="booking-filters">
      <div className="action-row" role="group" aria-label="Trạng thái đơn">
        {(Object.keys(tabs) as Tab[]).map(key => <button key={key} aria-pressed={tab===key}
          className={`btn btn-small ${tab===key?'btn-primary':'btn-outline'}`}
          onClick={() => { setTab(key); setPage(0) }}>
          {tabs[key]}{counts && <span>({counts[key]})</span>}
        </button>)}
      </div>
      <label className="field"><span>Sắp xếp theo</span>
        <select value={sort} onChange={e => { setSort(e.target.value); setPage(0) }}>
          <option value="start_asc">Giờ thuê sớm nhất</option>
          <option value="start_desc">Giờ thuê muộn nhất</option>
          <option value="created_desc">Ngày tạo đơn mới nhất</option>
          <option value="created_asc">Ngày tạo đơn cũ nhất</option>
        </select>
      </label>
    </div>}
    <ErrorNotice message={error}/>
    {loading ? <Loading/> : error ? null : !items.length
      ? <EmptyState icon={<CalendarDays size={36}/>} title="Chưa có đơn đặt sân">{owner?'Không có đơn nào trong mục này.':'Đơn đặt mới sẽ xuất hiện ở đây.'}</EmptyState>
      : <div className="booking-stack">{items.map(b => <BookingCard key={b.id} booking={b} role={mode} afterChange={refresh}/>)}</div>}
    {owner && !loading && !error && pages > 1 && <div className="pagination">
      <button className="btn btn-outline btn-small" disabled={!page} onClick={()=>setPage(page-1)}>Trước</button>
      <span>Trang {page+1} / {pages}</span>
      <button className="btn btn-outline btn-small" disabled={page+1>=pages} onClick={()=>setPage(page+1)}>Sau</button>
    </div>}
  </div>
}
