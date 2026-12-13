import { useRef, useState, type FormEvent, type ReactNode } from 'react'
import { services, budgets } from '../data'
import { ApiError, submitContact, joinWaitlist, joinCommunity } from '../lib/api'

const emailRe = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
const CONSENT = 'I agree to receive occasional ByteNest community updates by email. I can withdraw consent at any time.'

function Field({ id, label, error, children, hint }: { id: string; label: string; error?: string; children: ReactNode; hint?: string }) {
  return <div className="field"><label htmlFor={id}>{label}</label>{children}{hint && !error && <p className="hint">{hint}</p>}{error && <p className="err" id={`${id}-e`} role="alert">{error}</p>}</div>
}

function Honeypot({ value, onChange }: { value: string; onChange: (v: string) => void }) {
  return (
    <div aria-hidden="true" style={{ position: 'absolute', left: '-9999px', width: 1, height: 1, overflow: 'hidden' }}>
      <label>Leave this field empty<input tabIndex={-1} autoComplete="off" name="website" value={value} onChange={e => onChange(e.target.value)} /></label>
    </div>
  )
}

type Result = { kind: 'ok' | 'error'; msg: string }

export function ContactForm() {
  const empty = { name: '', email: '', org: '', service: '', budget: budgets[0], subject: '', desc: '', website: '' }
  const [v, setV] = useState(empty)
  const [errs, setErrs] = useState<Record<string, string>>({})
  const [res, setRes] = useState<Result | null>(null)
  const [busy, setBusy] = useState(false)
  const inFlight = useRef(false)
  const set = (k: keyof typeof empty) => (e: { target: { value: string } }) => setV({ ...v, [k]: e.target.value })
  const props = (k: keyof typeof empty) => ({ id: k, name: k, value: v[k], onChange: set(k), 'aria-invalid': !!errs[k], 'aria-describedby': errs[k] ? `${k}-e` : undefined })

  async function onSubmit(e: FormEvent) {
    e.preventDefault()
    if (inFlight.current) return
    const x: Record<string, string> = {}
    if (v.name.trim().length < 2) x.name = 'Please enter your name.'
    if (!emailRe.test(v.email.trim())) x.email = 'Please enter a valid email address.'
    if (!v.service) x.service = 'Please choose a service.'
    if (v.desc.trim().length < 20) x.desc = 'Please describe your project in at least 20 characters.'
    setErrs(x); setRes(null)
    if (Object.keys(x).length) { document.getElementById(Object.keys(x)[0])?.focus(); return }
    inFlight.current = true; setBusy(true)
    try {
      const r = await submitContact({ name: v.name.trim(), email: v.email.trim(), organisation: v.org.trim() || undefined, service: v.service, budget: v.budget,
        subject: v.subject.trim() || undefined, description: v.desc.trim(), website: v.website })
      setRes({ kind: 'ok', msg: r.reference ? `${r.message} Your reference is ${r.reference}.` : r.message })
      setV(empty)
    } catch (err) {
      if (err instanceof ApiError) {
        const map: Record<string, string> = { description: 'desc', organisation: 'org' }
        const fe: Record<string, string> = {}
        Object.entries(err.fields).forEach(([k, m]) => { fe[map[k] ?? k] = m })
        setErrs(fe)
        setRes({ kind: 'error', msg: err.message })
      } else setRes({ kind: 'error', msg: 'Something went wrong. Please try again.' })
    } finally { inFlight.current = false; setBusy(false) }
  }

  return (
    <form className="form" onSubmit={onSubmit} noValidate>
      <Honeypot value={v.website} onChange={w => setV({ ...v, website: w })} />
      <div className="row2">
        <Field id="name" label="Name" error={errs.name}><input {...props('name')} autoComplete="name" maxLength={100} /></Field>
        <Field id="email" label="Email" error={errs.email}><input {...props('email')} type="email" autoComplete="email" maxLength={254} /></Field>
      </div>
      <div className="row2">
        <Field id="org" label="Organisation (optional)" error={errs.org}><input {...props('org')} autoComplete="organization" maxLength={150} /></Field>
        <Field id="subject" label="Subject (optional)" error={errs.subject}><input {...props('subject')} maxLength={150} /></Field>
      </div>
      <div className="row2">
        <Field id="service" label="Service required" error={errs.service}>
          <select {...props('service')}><option value="">Select a service</option>{services.map(s => <option key={s.id}>{s.title}</option>)}<option>Not sure yet</option></select>
        </Field>
        <Field id="budget" label="Budget range" error={errs.budget}><select {...props('budget')}>{budgets.map(b => <option key={b}>{b}</option>)}</select></Field>
      </div>
      <Field id="desc" label="Project description" error={errs.desc} hint="What are you trying to achieve, and who will use it?"><textarea {...props('desc')} maxLength={5000} /></Field>
      <div><button className="btn btn--primary" disabled={busy}>{busy ? 'Sending…' : 'Send enquiry'}</button></div>
      {res && <div className={`notice ${res.kind === 'ok' ? 'notice--ok' : ''}`} role={res.kind === 'ok' ? 'status' : 'alert'}>{res.msg}</div>}
    </form>
  )
}

export function EmailSignup({ kind, label }: { kind: 'waitlist' | 'community'; label: string }) {
  const [email, setEmail] = useState('')
  const [consent, setConsent] = useState(false)
  const [website, setWebsite] = useState('')
  const [err, setErr] = useState('')
  const [res, setRes] = useState<Result | null>(null)
  const [busy, setBusy] = useState(false)
  const inFlight = useRef(false)
  const id = `su-${kind}`

  async function onSubmit(e: FormEvent) {
    e.preventDefault()
    if (inFlight.current) return
    setRes(null)
    if (!emailRe.test(email.trim())) { setErr('Please enter a valid email address.'); return }
    if (kind === 'community' && !consent) { setErr('Please tick the box to agree to community updates.'); return }
    setErr(''); inFlight.current = true; setBusy(true)
    try {
      const r = kind === 'waitlist' ? await joinWaitlist(email.trim(), website) : await joinCommunity(email.trim(), consent, website)
      setRes({ kind: 'ok', msg: r.message }); setEmail(''); setConsent(false)
    } catch (e2) {
      setRes({ kind: 'error', msg: e2 instanceof ApiError ? (e2.fields.email || e2.fields.consent || e2.message) : 'Something went wrong. Please try again.' })
    } finally { inFlight.current = false; setBusy(false) }
  }

  return (
    <form className="form" onSubmit={onSubmit} noValidate>
      <Honeypot value={website} onChange={setWebsite} />
      <Field id={id} label={label} error={err}><input id={id} type="email" value={email} onChange={e => setEmail(e.target.value)} autoComplete="email" maxLength={254} aria-invalid={!!err} /></Field>
      {kind === 'community' && (
        <label style={{ display: 'flex', gap: 10, alignItems: 'flex-start', fontSize: '.9375rem' }}>
          <input type="checkbox" checked={consent} onChange={e => setConsent(e.target.checked)} style={{ marginTop: 5 }} /> <span>{CONSENT}</span>
        </label>
      )}
      <div><button className="btn btn--primary" disabled={busy}>{busy ? 'Submitting…' : kind === 'waitlist' ? 'Register interest' : 'Join the community'}</button></div>
      {res && <div className={`notice ${res.kind === 'ok' ? 'notice--ok' : ''}`} role={res.kind === 'ok' ? 'status' : 'alert'}>{res.msg}</div>}
    </form>
  )
}
