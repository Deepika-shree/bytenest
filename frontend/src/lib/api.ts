const BASE = ((import.meta.env.VITE_API_BASE_URL as string | undefined) || '/api/v1').replace(/\/$/, '')

export class ApiError extends Error {
  status: number
  code: string
  fields: Record<string, string>
  constructor(status: number, code: string, message: string, fields: Record<string, string> = {}) {
    super(message)
    this.status = status
    this.code = code
    this.fields = fields
  }
}

async function csrfToken(): Promise<string> {
  const res = await fetch(`${BASE}/admin/auth/csrf`, {
    method: 'GET',
    headers: { Accept: 'application/json' },
    credentials: 'include',
  })

  if (!res.ok) {
    throw new ApiError(res.status, 'csrf_unavailable', 'Could not verify your admin session. Please sign in again.')
  }

  const data = await res.json() as { csrf_token?: string }

  if (!data.csrf_token) {
    throw new ApiError(403, 'csrf_unavailable', 'Could not obtain the security token. Please sign in again.')
  }

  return data.csrf_token
}

type Opts = { method?: 'GET' | 'POST' | 'PATCH'; body?: unknown; signal?: AbortSignal }

function friendly(status: number, serverMessage?: string, code?: string): string {
  if (status === 401 && code !== 'invalid_credentials') return 'Your session has expired. Please sign in again.'
  if (status === 429) return 'Too many attempts. Please wait a while and try again.'
  if (status >= 500) return 'Something went wrong on our side. Please try again later.'
  return serverMessage || 'The request could not be completed.'
}

export async function api<T>(path: string, opts: Opts = {}): Promise<T> {
  const method = opts.method ?? 'GET'
  const headers: Record<string, string> = { Accept: 'application/json' }
  if (opts.body !== undefined) headers['Content-Type'] = 'application/json'
  if (method !== 'GET' && path.startsWith('/admin') && path !== '/admin/auth/login') {
  headers['X-CSRF-Token'] = await csrfToken()
}
  let res: Response
  try {
    res = await fetch(BASE + path, { method, headers, credentials: 'include', signal: opts.signal, body: opts.body !== undefined ? JSON.stringify(opts.body) : undefined })
  } catch {
    throw new ApiError(0, 'network', 'Could not reach the server. Check your connection and try again.')
  }
  if (res.status === 204) return undefined as T
  let data: unknown = null
  try { data = await res.json() } catch { /* non-JSON body */ }
  if (res.status === 401 && path.startsWith('/admin') && path !== '/admin/auth/login' && path !== '/admin/auth/me') {
    window.dispatchEvent(new Event('bn:session-expired'))
  }
  if (!res.ok) {
    const err = (data as { error?: { code?: string; message?: string; fields?: Record<string, string> } } | null)?.error
    throw new ApiError(res.status, err?.code ?? 'error', friendly(res.status, err?.message, err?.code), err?.fields ?? {})
  }
  return data as T
}

export const apiBase = BASE
export type Contact = { name: string; email: string; organisation?: string; service: string; budget: string; subject?: string; description: string; website: string }
export const submitContact = (b: Contact) => api<{ message: string; reference?: string }>('/contact', { method: 'POST', body: b })
export const joinWaitlist = (email: string, website: string) => api<{ message: string }>('/waitlist/bizflow', { method: 'POST', body: { email, website } })
export const joinCommunity = (email: string, consent: boolean, website: string) => api<{ message: string }>('/community/join', { method: 'POST', body: { email, consent, website } })
