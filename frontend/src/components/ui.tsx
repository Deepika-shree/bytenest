import { useEffect, useState, type ReactNode } from 'react'
import { Link, NavLink, useLocation } from 'react-router-dom'
import { Globe, AppWindow, Workflow, PenTool, LifeBuoy, ArrowRight, Menu, X, Mail, Phone, Github, Linkedin } from 'lucide-react'
import { SITE } from '../config/site'
import type { Service } from '../data'
import { services } from '../data'


function setMeta(attr: 'name' | 'property', key: string, value: string) {
  let el = document.head.querySelector<HTMLMetaElement>(`meta[${attr}="${key}"]`)
  if (!el) { el = document.createElement('meta'); el.setAttribute(attr, key); document.head.appendChild(el) }
  el.setAttribute('content', value)
}

export function useSeo(title: string, description: string) {
  useEffect(() => {
    const full = title === 'Home' ? 'ByteNest Technologies | Software development and digital products' : `${title} | ByteNest Technologies`
    document.title = full
    setMeta('name', 'description', description)
    setMeta('property', 'og:title', full)
    setMeta('property', 'og:description', description)
    setMeta('property', 'og:url', window.location.href)
    setMeta('name', 'twitter:title', full)
    setMeta('name', 'twitter:description', description)
  }, [title, description])
}

export function ContactDetails() {
  return (
    <ul className="contact-list">
      <li><Mail size={18} aria-hidden /><a className="tlink" href={`mailto:${SITE.email}`}>{SITE.email}</a></li>
      <li><Phone size={18} aria-hidden /><a className="tlink" href={SITE.phoneHref}>{SITE.phoneDisplay}</a></li>
      <li><Linkedin size={18} aria-hidden /><a className="tlink" href={SITE.linkedin} target="_blank" rel="noopener noreferrer">LinkedIn<span className="sr"> (opens in a new tab)</span></a></li>
      <li><Github size={18} aria-hidden /><a className="tlink" href={SITE.github} target="_blank" rel="noopener noreferrer">GitHub<span className="sr"> (opens in a new tab)</span></a></li>
    </ul>
  )
}

export const icons = { globe: Globe, app: AppWindow, ai: Workflow, design: PenTool, support: LifeBuoy }
export function ServiceIcon({ s, size = 28 }: { s: Service; size?: number }) {
  const I = icons[s.icon]; return <I size={size} strokeWidth={1.5} aria-hidden />
}

export function Logo() {
  return (
    <Link to="/" className="brand" aria-label="ByteNest Technologies home">
      <svg width="30" height="30" viewBox="0 0 32 32" aria-hidden><rect width="32" height="32" fill="#142B3A"/><path d="M8 9h16v4H8zM8 15h10v4H8zM8 21h16v4H8z" fill="#F7F7F4"/><rect x="20" y="15" width="4" height="4" fill="#2463A6"/></svg>
      <span>ByteNest<small>Technologies</small></span>
    </Link>
  )
}

const links = [['/', 'Home'], ['/about', 'About'], ['/services', 'Services'], ['/products', 'Products'], ['/community', 'Community'], ['/insights', 'Insights'], ['/contact', 'Contact']]

export function Header() {
  const [open, setOpen] = useState(false)
  const { pathname } = useLocation()
  useEffect(() => setOpen(false), [pathname])
  return (
    <header className="header">
      <div className="container header__in">
        <Logo />
        <button className="menu-btn" aria-expanded={open} aria-controls="nav" aria-label={open ? 'Close menu' : 'Open menu'} onClick={() => setOpen(!open)}>
          {open ? <X size={20} /> : <Menu size={20} />}
        </button>
        <nav id="nav" className={`nav ${open ? 'open' : ''}`} aria-label="Primary">
          {links.map(([to, label]) => (
            <NavLink key={to} to={to} end={to === '/'} className={({ isActive }) => `nl ${isActive ? 'active' : ''}`}>{label}</NavLink>
          ))}
          <Link to="/contact" className="btn btn--primary btn--sm">Start a Project</Link>
        </nav>
      </div>
    </header>
  )
}

export function Footer() {
  return (
    <footer className="footer">
      <div className="container">
        <div className="footer__grid">
          <div>
            <Logo />
            <p style={{ marginTop: 16, maxWidth: '38ch' }}>Engineering practical digital solutions for a connected world.</p>
            <ul className="footer__contact">
              <li><a href={`mailto:${SITE.email}`}>{SITE.email}</a></li>
              <li><a href={SITE.phoneHref}>{SITE.phoneDisplay}</a></li>
            </ul>
            <div className="socials">
              <a href={SITE.linkedin} target="_blank" rel="noopener noreferrer" aria-label="ByteNest founder on LinkedIn (opens in a new tab)"><Linkedin size={18} aria-hidden /></a>
              <a href={SITE.github} target="_blank" rel="noopener noreferrer" aria-label="Founder on GitHub (opens in a new tab)"><Github size={18} aria-hidden /></a>
              <a href={`mailto:${SITE.email}`} aria-label="Email ByteNest"><Mail size={18} aria-hidden /></a>
            </div>
          </div>
          <div><h4>Company</h4><ul>{links.filter(l => ['/about','/community','/insights','/contact'].includes(l[0])).map(([to,l]) => <li key={to}><Link to={to}>{l}</Link></li>)}</ul></div>
          <div><h4>Services</h4><ul>{services.map(s => <li key={s.id}><Link to={`/services#${s.id}`}>{s.title}</Link></li>)}</ul></div>
          <div><h4>Products</h4><ul><li><Link to="/products">BizFlow <span style={{opacity:.7}}>(in development)</span></Link></li></ul></div>
        </div>
        <div className="footer__base">
          <span>© {new Date().getFullYear()} ByteNest Technologies. All rights reserved.</span>
          <span><Link to="/privacy">Privacy policy</Link> &nbsp;·&nbsp; <Link to="/terms">Terms and conditions</Link></span>
        </div>
      </div>
    </footer>
  )
}

export function PageHead({ eyebrow, title, lead }: { eyebrow: string; title: string; lead?: string }) {
  return (
    <section className="phead"><div className="container rise">
      <p className="eyebrow">{eyebrow}</p><h1>{title}</h1>{lead && <p className="lead">{lead}</p>}
    </div></section>
  )
}

export function TLink({ to, children }: { to: string; children: ReactNode }) {
  return <Link to={to} className="tlink">{children} <ArrowRight size={16} aria-hidden /></Link>
}

export function CtaBand({ title = 'Have an idea worth building?', text = "Let's turn your requirements into a practical digital solution.", button = 'Start a Conversation' }) {
  return (
    <section className="section section--dark"><div className="container cta-band">
      <div><h2 style={{ maxWidth: '16ch' }}>{title}</h2></div>
      <div><p className="lead" style={{ marginBottom: 24 }}>{text}</p><Link to="/contact" className="btn btn--primary">{button}</Link></div>
    </div></section>
  )
}

export function BizFlowMock() {
  const rows = [['Sample Lead A', 'Website form', 'New', '14 Dec'], ['Sample Lead B', 'WhatsApp', 'Contacted', '15 Dec'], ['Sample Lead C', 'Phone call', 'Follow-up due', '12 Dec'], ['Sample Lead D', 'Walk-in', 'Won', '—']]
  return (
    <figure className="mock" style={{ margin: 0 }}>
      <div className="mock__bar"><span>BizFlow · Leads</span><span>Design preview</span></div>
      <div className="mock__body">
        <div className="mock__side"><div className="on">Leads</div><div>Follow-ups</div><div>Reports</div><div>Export</div></div>
        <div className="mock__main"><table><thead><tr><th>Name</th><th>Source</th><th>Status</th><th>Next follow-up</th></tr></thead><tbody>
          {rows.map(r => <tr key={r[0]}>{r.map((c, i) => <td key={i}>{c}</td>)}</tr>)}
        </tbody></table></div>
      </div>
      <figcaption className="mock__note">Illustrative mockup with demonstration data. BizFlow is in development and not yet available.</figcaption>
    </figure>
  )
}
