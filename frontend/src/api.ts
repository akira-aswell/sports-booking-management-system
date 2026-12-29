export class ApiError extends Error {
  constructor(public status: number, message: string) { super(message) }
}

export async function request<T>(path: string, options: RequestInit = {}, token?: string | null): Promise<T> {
  const response = await fetch(`/api${path}`, {
    ...options,
    headers: {
      ...(options.body ? { 'Content-Type': 'application/json' } : {}),
      ...(token ? { Authorization: `Bearer ${token}` } : {}),
      ...(options.headers || {})
    }
  }).catch(() => { throw new ApiError(0, 'Không thể kết nối. Vui lòng kiểm tra mạng và thử lại.') })
  if (response.status === 204) return undefined as T
  const data = await response.json().catch(() => null)
  if (!response.ok) {
    const message = data?.detail
    if (response.status >= 500) throw new ApiError(response.status, 'Hệ thống tạm thời gián đoạn. Vui lòng thử lại.')
    if (response.status === 422 && path.startsWith('/sports')) {
      throw new ApiError(422, 'Tên môn cần từ 2 đến 100 ký tự.')
    }
    throw new ApiError(response.status, typeof message === 'string'
      ? message : 'Thông tin chưa hợp lệ. Vui lòng kiểm tra và thử lại.')
  }
  return data as T
}

export const money = (amount: string | number) => new Intl.NumberFormat('vi-VN').format(Number(amount)) + 'đ'
export const shortTime = (iso: string) => new Intl.DateTimeFormat('vi-VN', { timeZone: 'Asia/Ho_Chi_Minh', hour: '2-digit', minute: '2-digit', hour12: false }).format(new Date(iso))
export const dateVietnam = (iso: string) => new Intl.DateTimeFormat('vi-VN', { timeZone: 'Asia/Ho_Chi_Minh', dateStyle: 'short', timeStyle: 'short' }).format(new Date(iso))
export const tomorrowVietnam = () => new Date(Date.now() + 7 * 3600_000 + 24 * 3600_000).toISOString().slice(0, 10)

export const toVietnamISO = (localDateTime: string) => `${localDateTime}:00+07:00`
export const localVietnamInput = (iso: string) => new Date(new Date(iso).getTime() + 7 * 3600_000).toISOString().slice(0, 16)
export const tomorrowEveningInput = () => `${tomorrowVietnam()}T18:00`
export const bookingStatus = (s: string) => ({PENDING:'Chờ chủ sân duyệt', CONFIRMED:'Đã xác nhận', CANCELLED:'Đơn đặt sân đã bị hủy', REJECTED:'Chủ sân từ chối yêu cầu đặt sân'}[s] || s)
export const paymentStatus = (s: string) => ({UNPAID:'Chưa thanh toán',SUBMITTED:'Chờ xác minh (demo)',PAID:'Đã xác nhận (demo)',REFUND_REVIEW:'Cần xử lý hoàn tiền'}[s] || s)
export const tournamentStatus = (s: string) => ({OPEN:'Đang nhận đội',IN_PROGRESS:'Đang thi đấu',COMPLETED:'Đã kết thúc',CANCELLED:'Đã hủy'}[s] || s)
