import { services } from '../data'
import { useSeo, PageHead, CtaBand } from '../components/ui'

export default function Services() {
  useSeo('Services', 'Website development, custom software, AI and automation, UI/UX design and maintenance from ByteNest Technologies.')
  return (
    <>
      <PageHead eyebrow="Services" title="Software and web services, scoped clearly." lead="Every project starts with a written scope, agreed deliverables and a payment schedule." />
      <div className="container"><nav aria-label="Services index" className="filters">{services.map(s => <a key={s.id} href={`#${s.id}`} className="tlink" style={{ paddingBottom: 10 }}>{s.title}</a>)}</nav></div>
      {services.map((s, i) => (
        <section key={s.id} id={s.id} className="section" style={{ scrollMarginTop: 68 }}>
          <div className="container sdetail">
            <div><p className="eyebrow">{String(i + 1).padStart(2, '0')}</p><h2 style={{ fontSize: '1.75rem', marginBottom: 12 }}>{s.title}</h2><p className="muted">{s.blurb}</p></div>
            <ul>{s.items.map(it => <li key={it}>{it}</li>)}</ul>
          </div>
        </section>
      ))}
      <CtaBand title="Tell us what you need." text="Send a short description and we will reply with questions or a proposed scope." button="Send a Project Enquiry" />
    </>
  )
}
