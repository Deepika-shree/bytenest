import { Link } from 'react-router-dom'
import { services, process, differentiators } from '../data'
import { useSeo, ServiceIcon, TLink, CtaBand, BizFlowMock } from '../components/ui'

export default function Home() {
  useSeo('Home', 'ByteNest Technologies designs and develops websites, custom software and digital products for businesses, startups and institutions.')
  return (
    <>
      <section className="hero"><div className="container hero__grid">
        <div className="rise">
          <p className="eyebrow">SOFTWARE DEVELOPMENT · DIGITAL PRODUCTS · ENGINEERING</p>
          <h1 style={{ maxWidth: "14ch" }}>Thoughtful engineering. Practical digital solutions.</h1>
          <p className="lead">We design and develop websites, software applications and digital products that help businesses turn ideas into useful technology.</p>
          <div className="cta-row">
            <Link to="/contact" className="btn btn--primary">Discuss a Project</Link>
            <Link to="/products" className="btn btn--secondary">Explore Our Products</Link>
          </div>
        </div>
        <div className="stack rise" role="img" aria-label="Diagram of the four layers of a typical ByteNest project: interface, application, data and operations">
          <div className="stack__cap"><span>Anatomy of a typical project</span><span>Reference diagram</span></div>
          {[['Interface','Responsive design, accessible components, clear navigation.'],['Application','Business logic, authentication, integrations and APIs.'],['Data','Structured database, backups, export and reporting.'],['Operations','Hosting, monitoring, updates and support.']].map(([a,b], i) => (
            <div className="stack__row" key={a}><b>{String(i + 1).padStart(2, '0')} {a}</b><span>{b}</span></div>
          ))}
        </div>
      </div></section>

      <section className="section section--tight"><div className="container split">
        <div><h2>Technology should solve real problems.</h2></div>
        <div><p className="lead" style={{ maxWidth: '56ch' }}>At ByteNest, we combine thoughtful design and engineering to create digital solutions that are practical, reliable and built to grow.</p>
        <p className="muted" style={{ marginTop: 20, maxWidth: '56ch' }}>ByteNest is an emerging company. We take on client work and are building our own products alongside it.</p></div>
      </div></section>

      <section className="section"><div className="container">
        <div className="split" style={{ marginBottom: 48 }}><div><h2>What we build</h2></div><p className="lead">Four areas of work, with maintenance and support to keep everything running after launch.</p></div>
        <ul className="svc-list">
          {services.slice(0, 4).map(s => (
            <li key={s.id}><ServiceIcon s={s} /><h3>{s.title}</h3><p>{s.short}</p><TLink to={`/services#${s.id}`}>Details</TLink></li>
          ))}
        </ul>
      </div></section>

      <section className="section section--mist"><div className="container prod">
        <div>
          <p className="eyebrow">Featured product</p>
          <h2 style={{ marginBottom: 12 }}>BizFlow</h2>
          <p style={{ marginBottom: 16 }}><span className="tag">In development</span></p>
          <p className="lead" style={{ marginBottom: 24 }}>A small business enquiry and customer management platform that helps teams capture enquiries, track leads and keep up with follow-ups.</p>
          <TLink to="/products">About BizFlow</TLink>
        </div>
        <BizFlowMock />
      </div></section>

      <section className="section section--dark"><div className="container">
        <h2 style={{ marginBottom: 48 }}>A clear process, from first call to support.</h2>
        <ol className="steps" style={{ listStyle: 'none', margin: 0, padding: 0 }}>
          {process.map(p => <li key={p.n}><span className="n">{p.n}</span><h3>{p.t}</h3><p>{p.d}</p></li>)}
        </ol>
      </div></section>

      <section className="section"><div className="container split">
        <div><h2>What you can expect</h2></div>
        <div className="defs">{differentiators.map(([t, d]) => <div key={t}><h3 style={{ fontSize: '1.0625rem' }}>{t}</h3><p>{d}</p></div>)}</div>
      </div></section>
      <CtaBand />
    </>
  )
}
