import { useCallback, useEffect, useRef, useState, type FormEvent } from 'react'
import { Link, NavLink, Route, Routes, useNavigate, useParams, useSearchParams } from 'react-router-dom'
import { ApiError, api, apiBase } from '../lib/api'
import '../styles/admin.css'

type Message = { id: string; direction: 'inbound' | 'outbound'; sender_email: string; recipient_email: string; subject: string; message_body: string; provider_message_id: string | null; delivery_status: string; error_detail: string | null; created_at: string; sent_at: string | null }
type Item = { id: string; reference: string; name: string; email: string; organisation: string | null; service: string; budget: string; subject: string; status: string; created_at: string }
type Detail = Item & { description: string; updated_at: string; messages: Message[] }
type Page<T> = { items: T[]; total: number; page: number; page_size: number }

const STATUSES = ['new', 'in_progress', 'replied', 'closed']
const label = (s: string) => s.replace('_', ' ').replace(/^./, c => c.toUpperCase())
const when = (d: string) => new Date(d).toLocaleString('en-IN', { dateStyle: 'medium', timeStyle: 'short' })
const DELIVERY: Record<string, string> = {
  received: 'Received via the website form', sending: 'Sending…', accepted: 'Accepted by the email server (inbox delivery is not confirmed)',
  delivered: 'Delivered', bounced: 'Bounced', failed: 'Failed to send',
}

function Login({ onLogin, notice }: { onLogin: (email: string) => void; notice?: string }) {
  const [email, setEmail] = useState(''); const [password, setPassword] = useState('')
  const [err, setErr] = useState(''); const [busy, setBusy] = useState(false)
  async function submit(e: FormEvent) {
    e.preventDefault(); if (busy) return
    setBusy(true); setErr('')
    try { const r = await api<{ email: string }>('/admin/auth/login', { method: 'POST', body: { email, password } }); onLogin(r.email) }
    catch (x) { setErr(x instanceof ApiError ? x.message : 'Sign-in failed. Please try again.') } finally { setBusy(false) }
  }
  return (
    <div className="adm-login">
      <form className="form" onSubmit={submit}>
        <h1 style={{ fontSize: '1.75rem' }}>ByteNest admin</h1>
        {notice && <div className="notice" role="status">{notice}</div>}
        <div className="field"><label htmlFor="a-email">Email</label><input id="a-email" type="email" autoComplete="username" value={email} onChange={e => setEmail(e.target.value)} required /></div>
        <div className="field"><label htmlFor="a-pw">Password</label><input id="a-pw" type="password" autoComplete="current-password" value={password} onChange={e => setPassword(e.target.value)} required /></div>
        {err && <div className="notice" role="alert">{err}</div>}
        <button className="btn btn--primary" disabled={busy}>{busy ? 'Signing in…' : 'Sign in'}</button>
      </form>
    </div>
  )
}

function Overview() {
  const [s, setS] = useState<Record<string, number> | null>(null); const [err, setErr] = useState('')
  useEffect(() => {
    const count = (p: string) => api<Page<unknown>>(p).then(r => r.total)
    Promise.all([
      count('/admin/enquiries?page_size=1'),
      ...STATUSES.map(st => count(`/admin/enquiries?page_size=1&status=${st}`)),
      count('/admin/waitlist?page_size=1'), count('/admin/community?page_size=1'),
    ]).then(([total, n, p, r, c, w, m]) => setS({ total, new: n, in_progress: p, replied: r, closed: c, waitlist: w, community: m }))
      .catch(e => setErr(e.message))
  }, [])
  const tiles: [string, string, string | null][] = s ? [
    ['Total enquiries', String(s.total), '/admin/enquiries'], ['New', String(s.new), '/admin/enquiries?status=new'],
    ['In progress', String(s.in_progress), '/admin/enquiries?status=in_progress'], ['Replied', String(s.replied), '/admin/enquiries?status=replied'],
    ['Closed', String(s.closed), '/admin/enquiries?status=closed'], ['BizFlow waitlist', String(s.waitlist), '/admin/waitlist'], ['Community registrations', String(s.community), '/admin/community'],
  ] : []
  return (
    <>
      <h1>Overview</h1>
      {err && <div className="notice" role="alert">{err}</div>}
      {!s && !err && <p className="muted">Loading…</p>}
      {s && <ul className="adm-stats">{tiles.map(([t, v, to]) => <li key={t}><Link to={to!}><span className="num">{v}</span><span>{t}</span></Link></li>)}</ul>}
      {s && <p className="muted" style={{ marginTop: 16 }}>Figures are live counts from the database.</p>}
    </>
  )
}

function EnquiryList() {
  const [sp] = useSearchParams()
  const initial = STATUSES.includes(sp.get('status') ?? '') ? (sp.get('status') as string) : ''
  const [q, setQ] = useState(''); const [status, setStatus] = useState(initial); const [page, setPage] = useState(1)
  const [applied, setApplied] = useState({ q: '', status: initial })
  const [data, setData] = useState<Page<Item> | null>(null); const [err, setErr] = useState('')
  useEffect(() => {
    const p = new URLSearchParams({ page: String(page) }); if (applied.q) p.set('q', applied.q); if (applied.status) p.set('status', applied.status)
    setErr(''); api<Page<Item>>(`/admin/enquiries?${p}`).then(setData).catch(e => setErr(e.message))
  }, [applied, page])
  const exp = new URLSearchParams(); if (applied.q) exp.set('q', applied.q); if (applied.status) exp.set('status', applied.status)
  const pages = data ? Math.max(1, Math.ceil(data.total / data.page_size)) : 1
  return (
    <>
      <h1>Enquiries</h1>
      <form className="adm-filters" onSubmit={e => { e.preventDefault(); setPage(1); setApplied({ q, status }) }}>
        <div className="field"><label htmlFor="f-q">Search by name, email, subject or reference</label><input id="f-q" value={q} onChange={e => setQ(e.target.value)} /></div>
        <div className="field"><label htmlFor="f-s">Status</label><select id="f-s" value={status} onChange={e => setStatus(e.target.value)}><option value="">All</option>{STATUSES.map(s => <option key={s} value={s}>{label(s)}</option>)}</select></div>
        <button className="btn btn--secondary">Apply</button>
        <a className="btn btn--secondary" href={`${apiBase}/admin/enquiries/export.csv?${exp}`}>Export CSV</a>
      </form>
      {err && <div className="notice" role="alert">{err}</div>}
      {!data && !err && <p className="muted">Loading…</p>}
      {data && (
        <>
          <div className="adm-table" tabIndex={0} role="region" aria-label="Enquiries table, scrolls horizontally on small screens"><table>
            <thead><tr><th>Received</th><th>Name and email</th><th>Subject</th><th>Service</th><th>Status</th></tr></thead>
            <tbody>{data.items.map(i => (
              <tr key={i.id}><td>{when(i.created_at)}</td><td>{i.name}<br /><span className="muted">{i.email}</span></td>
                <td><Link className="tlink" to={`/admin/enquiries/${i.id}`}>{i.subject}</Link><br /><span className="muted">{i.reference}</span></td>
                <td>{i.service}</td><td><span className="tag">{label(i.status)}</span></td></tr>))}
              {!data.items.length && <tr><td colSpan={5} className="muted">No enquiries match.</td></tr>}</tbody></table></div>
          <div className="adm-pager"><span className="muted">{data.total} total</span>
            <button className="btn btn--secondary btn--sm" disabled={page <= 1} onClick={() => setPage(page - 1)}>Previous</button>
            <span>Page {page} of {pages}</span>
            <button className="btn btn--secondary btn--sm" disabled={page >= pages} onClick={() => setPage(page + 1)}>Next</button></div>
        </>
      )}
    </>
  )
}

type ReplyProps = { enquiry: Detail; open: boolean; setOpen: (v: boolean) => void; body: string; setBody: (v: string) => void; onSent: () => void }

function ReplyBox({ enquiry, open, setOpen, body, setBody, onSent }: ReplyProps) {
  const [busy, setBusy] = useState(false); const [res, setRes] = useState<{ ok: boolean; msg: string } | null>(null)
  const key = useRef(crypto.randomUUID().replace(/-/g, ''))
  const inFlight = useRef(false)
  async function send(e: FormEvent) {
    e.preventDefault(); if (inFlight.current) return
    inFlight.current = true; setBusy(true); setRes(null)
    try {
      const m = await api<Message>(`/admin/enquiries/${enquiry.id}/reply`, { method: 'POST', body: { body, idempotency_key: key.current } })
      key.current = crypto.randomUUID().replace(/-/g, '')   // definitive answer received: the next click is a new message
      if (m.delivery_status === 'failed') setRes({ ok: false, msg: `Not sent: ${m.error_detail ?? 'the email server rejected it'}. Your text is kept below. Sending again creates a new attempt.` })
      else { setRes({ ok: true, msg: 'Accepted by the email server. This does not guarantee inbox delivery.' }); setBody(''); setOpen(false) }
      onSent()
    } catch (x) { setRes({ ok: false, msg: x instanceof ApiError ? x.message : 'Could not send.' }) }   // key is kept: retrying after a network error cannot double-send
    finally { inFlight.current = false; setBusy(false) }
  }
  const subject = enquiry.subject.toLowerCase().startsWith('re:') ? enquiry.subject : `Re: ${enquiry.subject}`
  return (
    <div className="adm-reply" id="reply">
      {res && <div className={`notice ${res.ok ? 'notice--ok' : ''}`} role={res.ok ? 'status' : 'alert'}>{res.msg}</div>}
      {!open ? <button className="btn btn--primary" onClick={() => setOpen(true)}>Reply to {enquiry.name}</button> : (
        <form className="form" onSubmit={send}>
          <dl className="adm-meta adm-meta--tight">
            <div><dt>To (customer)</dt><dd>{enquiry.name} &lt;{enquiry.email}&gt;</dd></div>
            <div><dt>From</dt><dd>The ByteNest business address (set on the server)</dd></div>
            <div><dt>Subject</dt><dd>{subject}</dd></div>
          </dl>
          <div className="field"><label htmlFor="r-body">Your reply</label><textarea id="r-body" value={body} onChange={e => setBody(e.target.value)} maxLength={10000} required style={{ minHeight: 200 }} /></div>
          <div className="cta-row"><button className="btn btn--primary" disabled={busy || body.trim().length < 2}>{busy ? 'Sending…' : 'Send reply'}</button>
            <button type="button" className="btn btn--secondary" onClick={() => setOpen(false)} disabled={busy}>Cancel</button></div>
        </form>)}
    </div>
  )
}

function EnquiryDetail() {
  const { id } = useParams(); const [d, setD] = useState<Detail | null>(null); const [err, setErr] = useState('')
  const [open, setOpen] = useState(false); const [draft, setDraft] = useState('')
  const load = useCallback(() => { api<Detail>(`/admin/enquiries/${id}`).then(setD).catch(e => setErr(e.message)) }, [id])
  useEffect(load, [load])
  async function setStatus(status: string) {
    try { setD(await api<Detail>(`/admin/enquiries/${id}/status`, { method: 'PATCH', body: { status } })) } catch (e) { setErr((e as Error).message) }
  }
  function retry(m: Message) { setDraft(m.message_body); setOpen(true); setTimeout(() => document.getElementById('reply')?.scrollIntoView({ behavior: 'smooth' }), 0) }
  if (err) return <div className="notice" role="alert">{err} <Link className="tlink" to="/admin/enquiries">Back to enquiries</Link></div>
  if (!d) return <p className="muted">Loading…</p>
  return (
    <>
      <p><Link className="tlink" to="/admin/enquiries">← All enquiries</Link></p>
      <h1 style={{ margin: '16px 0 8px' }}>{d.subject}</h1>
      <p className="muted">{d.reference} · received {when(d.created_at)}</p>
      <dl className="adm-meta">
        <div><dt>Name</dt><dd>{d.name}</dd></div>
        <div><dt>Email</dt><dd><a className="tlink" href={`mailto:${d.email}`}>{d.email}</a></dd></div>
        <div><dt>Organisation</dt><dd>{d.organisation || '—'}</dd></div>
        <div><dt>Service</dt><dd>{d.service}</dd></div><div><dt>Budget</dt><dd>{d.budget}</dd></div>
        <div><dt><label htmlFor="st">Status</label></dt><dd><select id="st" value={d.status} onChange={e => setStatus(e.target.value)}>{STATUSES.map(s => <option key={s} value={s}>{label(s)}</option>)}</select></dd></div>
      </dl>
      <h2 style={{ fontSize: '1.25rem', margin: '32px 0 12px' }}>Original enquiry and conversation</h2>
      <ol className="adm-thread">{d.messages.map((m, i) => (
        <li key={m.id} className={m.direction}>
          <div className="meta"><span>{m.direction === 'inbound' ? `${i === 0 ? 'Original enquiry from' : 'From'} ${m.sender_email}` : `Sent to ${m.recipient_email} from ${m.sender_email}`}</span><span>{when(m.created_at)}</span></div>
          <p style={{ whiteSpace: 'pre-wrap' }}>{m.message_body}</p>
          <p className={`status ${m.delivery_status}`}>{DELIVERY[m.delivery_status] ?? m.delivery_status}{m.error_detail ? `: ${m.error_detail}` : ''}</p>
          {m.direction === 'outbound' && m.delivery_status === 'failed' && <button className="btn btn--secondary btn--sm" onClick={() => retry(m)}>Retry as a new send</button>}
        </li>))}</ol>
      <ReplyBox enquiry={d} open={open} setOpen={setOpen} body={draft} setBody={setDraft} onSent={load} />
    </>
  )
}

function SimpleList({ path, title, cols }: { path: string; title: string; cols: [string, (r: Record<string, unknown>) => string][] }) {
  const [rows, setRows] = useState<Record<string, unknown>[] | null>(null); const [total, setTotal] = useState(0); const [err, setErr] = useState('')
  useEffect(() => { api<Page<Record<string, unknown>>>(path + '?page_size=200').then(r => { setRows(r.items); setTotal(r.total) }).catch(e => setErr(e.message)) }, [path])
  return (
    <>
      <h1>{title}</h1>{err && <div className="notice" role="alert">{err}</div>}
      {!rows && !err && <p className="muted">Loading…</p>}
      {rows && <><p className="muted">{total} total{total > rows.length ? ` (showing the latest ${rows.length})` : ''}</p>
        <div className="adm-table" tabIndex={0} role="region" aria-label={`${title} table`}><table><thead><tr>{cols.map(c => <th key={c[0]}>{c[0]}</th>)}</tr></thead>
          <tbody>{rows.map((r, i) => <tr key={i}>{cols.map(c => <td key={c[0]}>{c[1](r)}</td>)}</tr>)}{!rows.length && <tr><td colSpan={cols.length} className="muted">Nothing yet.</td></tr>}</tbody></table></div></>}
    </>
  )
}

function Profile({ email, onLogout }: { email: string; onLogout: () => void }) {
  return (
    <>
      <h1>Profile</h1>
      <dl className="adm-meta"><div><dt>Signed in as</dt><dd>{email}</dd></div></dl>
      <p className="muted" style={{ maxWidth: '60ch', marginBottom: 24 }}>Sessions expire automatically; you will be asked to sign in again. Administrator accounts are created on the server with a command-line tool. There is no public registration.</p>
      <button className="btn btn--secondary" onClick={onLogout}>Sign out</button>
    </>
  )
}

export default function AdminApp() {
  const [user, setUser] = useState<string | null | undefined>(undefined)
  const [expired, setExpired] = useState(false)
  const nav = useNavigate()
  useEffect(() => {
    document.title = 'Admin | ByteNest'
    const m = document.createElement('meta'); m.name = 'robots'; m.content = 'noindex,nofollow'; document.head.appendChild(m)
    api<{ email: string }>('/admin/auth/me').then(r => setUser(r.email)).catch(() => setUser(null))
    const onExpired = () => { setExpired(true); setUser(null) }
    window.addEventListener('bn:session-expired', onExpired)
    return () => { m.remove(); window.removeEventListener('bn:session-expired', onExpired) }
  }, [])
  async function logout() { try { await api('/admin/auth/logout', { method: 'POST' }) } catch { /* cookie may already be gone */ } finally { setExpired(false); setUser(null); nav('/admin') } }
  if (user === undefined) return <p className="muted" style={{ padding: 32 }}>Loading…</p>
  if (!user) return <Login onLogin={e => { setExpired(false); setUser(e) }} notice={expired ? 'Your session has expired. Please sign in again.' : undefined} />
  return (
    <div className="adm">
      <a className="skip" href="#admin-main">Skip to content</a>
      <header className="adm-bar"><strong>ByteNest admin</strong>
        <nav aria-label="Admin">
          <NavLink to="/admin" end>Overview</NavLink><NavLink to="/admin/enquiries">Enquiries</NavLink><NavLink to="/admin/waitlist">BizFlow waitlist</NavLink>
          <NavLink to="/admin/community">Community</NavLink><NavLink to="/admin/profile">Profile</NavLink>
        </nav>
        <button className="btn btn--secondary btn--sm" onClick={logout}>Sign out</button></header>
      <main className="adm-main" id="admin-main">
        <Routes>
          <Route index element={<Overview />} />
          <Route path="enquiries" element={<EnquiryList />} />
          <Route path="enquiries/:id" element={<EnquiryDetail />} />
          <Route path="waitlist" element={<SimpleList path="/admin/waitlist" title="BizFlow waitlist" cols={[['Email', r => String(r.email)], ['Registered', r => when(String(r.created_at))]]} />} />
          <Route path="community" element={<SimpleList path="/admin/community" title="Community registrations" cols={[['Email', r => String(r.email)], ['Consent to updates', r => (r.consent_updates ? 'Yes' : 'No')], ['Consented', r => when(String(r.consented_at))], ['Registered', r => when(String(r.created_at))]]} />} />
          <Route path="profile" element={<Profile email={user} onLogout={logout} />} />
          <Route path="*" element={<p>Page not found. <Link className="tlink" to="/admin">Overview</Link></p>} />
        </Routes>
      </main>
    </div>
  )
}
