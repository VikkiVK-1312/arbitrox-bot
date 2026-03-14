export const API_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000'

async function request<T>(path: string, options: RequestInit = {}, token?: string): Promise<T> {
  const headers: HeadersInit = {
    'Content-Type': 'application/json',
    ...(options.headers || {}),
  }

  if (token) headers.Authorization = `Bearer ${token}`

  const response = await fetch(`${API_URL}${path}`, {
    ...options,
    headers,
    cache: 'no-store',
  })

  if (!response.ok) {
    const text = await response.text()
    throw new Error(text || 'Request failed')
  }

  return response.json()
}

export type RiskSettings = {
  risk_per_trade_pct: number
  stop_loss_pct: number
  take_profit_pct: number
  max_daily_loss_pct: number
  max_open_positions: number
}

export type Bot = {
  id: number
  name: string
  strategy: string
  symbol: string
  timeframe: string
  paper_exchange: string
  is_active: boolean
  last_signal: string
  paper_balance: number
  risk_settings: RiskSettings
}

export async function login(email: string, password: string) {
  return request<{ access_token: string }>('/api/auth/login', {
    method: 'POST',
    body: JSON.stringify({ email, password }),
  })
}

export async function register(full_name: string, email: string, password: string) {
  return request<{ access_token: string }>('/api/auth/register', {
    method: 'POST',
    body: JSON.stringify({ full_name, email, password }),
  })
}

export async function fetchMe(token: string) {
  return request<{ id: number; email: string; full_name: string; is_admin: boolean }>('/api/auth/me', {}, token)
}

export async function fetchDashboard(token: string) {
  return request<{
    bot_count: number
    active_bots: number
    trade_count: number
    total_pnl: number
    bots: Array<{ id: number; name: string; strategy: string; symbol: string; timeframe: string; is_active: boolean; last_signal: string; paper_balance: number }>
    recent_trades: Array<{ id: number; symbol: string; side: string; strategy: string; pnl: number; status: string; entry_price: number; exit_price: number; quantity: number }>
  }>('/api/dashboard', {}, token)
}

export async function fetchBots(token: string) {
  return request<Bot[]>('/api/bots', {}, token)
}

export async function createBot(token: string, payload: { name: string; strategy: string; symbol: string; timeframe: string }) {
  return request<Bot>('/api/bots', {
    method: 'POST',
    body: JSON.stringify(payload),
  }, token)
}

export async function updateBot(token: string, botId: number, payload: Partial<{ name: string; strategy: string; symbol: string; timeframe: string }>) {
  return request<Bot>(`/api/bots/${botId}`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  }, token)
}

export async function toggleBot(token: string, botId: number) {
  return request<Bot>(`/api/bots/${botId}/toggle`, { method: 'POST' }, token)
}

export async function runBot(token: string, botId: number) {
  return request(`/api/bots/${botId}/run`, { method: 'POST' }, token)
}

export async function updateRisk(token: string, botId: number, payload: RiskSettings) {
  return request<Bot>(`/api/bots/${botId}/risk`, {
    method: 'PUT',
    body: JSON.stringify(payload),
  }, token)
}

export async function deleteBot(token: string, botId: number) {
  return request<{ deleted: boolean }>(`/api/bots/${botId}`, { method: 'DELETE' }, token)
}
