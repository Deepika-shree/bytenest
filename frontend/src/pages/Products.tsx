import { useSeo, PageHead, BizFlowMock } from '../components/ui'
import { EmailSignup } from '../components/forms'

export default function Products() {
  useSeo('Products', 'BizFlow, a small business enquiry and customer management platform from ByteNest, is in development.')
  const features = ['Business registration and login','Customer enquiry forms','Lead management dashboard','Customer status tracking','Follow-up dates and reminders','Basic reports and CSV export']
  return (
    <>
      <PageHead eyebrow="Products" title="Software we are building ourselves." lead="Our own products are developed alongside client work. Each is labelled with its real status." />
      <section className="section"><div className="container prod">
        <div>
          <p className="eyebrow">Product 01 · Status: In development</p>
          <h2 style={{ marginBottom: 16 }}>BizFlow</h2>
          <p className="lead">A simple business management platform designed to help small businesses organise customer enquiries, manage leads and stay on top of follow-ups.</p>
        </div>
        <BizFlowMock />
      </div></section>
      <section className="section section--mist"><div className="container two">
        <div><h3 style={{ marginBottom: 16 }}>Planned first-release features</h3>
          <ul className="plist">{features.map(f => <li key={f}>{f}</li>)}</ul>
          <p className="hint" style={{ marginTop: 12 }}>Features may change before release.</p></div>
        <div><h3 style={{ marginBottom: 16 }}>Intended users</h3>
          <p className="muted" style={{ marginBottom: 24 }}>Small businesses and independent operators who currently track enquiries across messages, calls and notebooks, for example training centres, clinics and local service providers.</p>
          <h3 style={{ marginBottom: 16 }}>Early access</h3>
          <EmailSignup kind="waitlist" label="Email address" />
          <p className="hint" style={{ marginTop: 12 }}>BizFlow is not yet available. Register interest and we will contact you when a pilot opens.</p></div>
      </div></section>
      <section className="section"><div className="container split">
        <div><p className="eyebrow">Roadmap</p><h2>In development</h2></div>
        <div className="defs">{[['BizFlow 1.0','Login, enquiries, leads and status.'],['BizFlow 1.1','Follow-up reminders and reports.'],['Later','Messaging integrations, multiple staff accounts and AI-assisted categorisation. No dates committed.']].map(([t,d]) => <div key={t}><h3 style={{fontSize:'1.0625rem'}}>{t}</h3><p>{d}</p></div>)}</div>
      </div></section>
    </>
  )
}
