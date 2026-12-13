import { Link } from 'react-router-dom'
import { useState } from 'react'
import { useSeo, PageHead, ContactDetails } from '../components/ui'
import { SITE } from '../config/site'

function FounderPhoto() {
  const [ok, setOk] = useState(true)
  if (!ok) return <div className="founder__ph" role="img" aria-label="Founder photograph to be added">DS</div>
  return <img className="founder__img" src="/images/founder.jpg" alt={`${SITE.founder}, founder of ByteNest`} width="480" height="600" loading="lazy" onError={() => setOk(false)} />
}

const values = [['Clarity','Plain language, written scope and honest timelines.'],['Reliability','Software that is tested and supported after delivery.'],['Simplicity','The simplest solution that solves the problem well.'],['Learning','Continuous improvement, and sharing what we learn.'],['Responsibility','Careful handling of client data and intellectual property.']]
export default function About() {
  useSeo('About', 'ByteNest Technologies is an emerging software company building practical digital solutions and its own products.')
  return (
    <>
      <PageHead eyebrow="About" title="An emerging software company, built carefully." lead="ByteNest Technologies develops digital solutions for businesses, startups, educational institutions and individuals." />
      <section className="section"><div className="container split">
        <div><h2>Who we are</h2></div>
        <div><p className="lead" style={{ marginBottom: 20 }}>ByteNest began as a small software studio. We take on client work in web and software development, and we are building our own products and a developer community alongside it.</p>
        <p className="muted" style={{ maxWidth: '60ch' }}>We are early in this journey, and we would rather say so plainly than overstate it. What we offer is careful work, direct communication and a long-term view.</p></div>
      </div></section>
      <section className="section section--mist"><div className="container two">
        <div><p className="eyebrow">Mission</p><h2 style={{ fontSize: '1.5rem', marginBottom: 20 }}>Make quality software accessible and practical.</h2>
          <ul className="plist">{['Make quality software accessible to small businesses.','Develop practical and scalable digital products.','Encourage innovation and collaboration among developers.','Build long-term relationships with customers.'].map(x => <li key={x}>{x}</li>)}</ul></div>
        <div><p className="eyebrow">Vision</p><h2 style={{ fontSize: '1.5rem', marginBottom: 20 }}>A trusted technology company.</h2>
          <p className="muted">To become a trusted technology company that develops useful digital products, empowers businesses through technology and creates opportunities for emerging developers.</p></div>
      </div></section>
      <section className="section"><div className="container split">
        <div><p className="eyebrow">Approach</p><h2>How we engineer</h2></div>
        <div className="defs">{[['Understand first','We confirm the problem and the users before choosing tools.'],['Build in increments','Small releases, tested early, with room to change course.'],['Document and hand over','Clear handover so you are never locked in to us.']].map(([t,d]) => <div key={t}><h3 style={{fontSize:'1.0625rem'}}>{t}</h3><p>{d}</p></div>)}</div>
      </div></section>
      <section className="section"><div className="container split">
        <div><p className="eyebrow">Values</p><h2>What guides our work</h2></div>
        <div className="defs">{values.map(([t,d]) => <div key={t}><h3 style={{fontSize:'1.0625rem'}}>{t}</h3><p>{d}</p></div>)}</div>
      </div></section>
      <section className="section section--mist" aria-labelledby="founder-h"><div className="container founder">
        <FounderPhoto />
        <div>
          <p className="eyebrow">Founder</p>
          <h2 id="founder-h">Deepika Shree M.</h2>
          <p className="muted" style={{ margin: '4px 0 24px' }}>Founder, ByteNest</p>
          <div className="founder__text">
            <p>Deepika Shree M. is the founder of ByteNest and a computer science student passionate about software engineering, emerging technologies and building practical digital solutions.</p>
            <p>With experience exploring full-stack development, artificial intelligence, Python, React and backend technologies, she enjoys transforming ideas into useful applications.</p>
            <p>Through academic projects, internships, technical collaborations and hackathon experiences, she has developed an interest in creating technology that solves real-world problems.</p>
            <p>With ByteNest, she aims to build a technology venture that combines software development services, innovative digital products and a collaborative developer community.</p>
          </div>
          <div style={{ marginTop: 24 }}><ContactDetails /></div>
        </div>
      </div></section>
      <section className="section"><div className="container split">
        <div><p className="eyebrow">Direction</p><h2>Where we are heading</h2></div>
        <p className="lead">Client services come first, then our own software products, then a developer community. We add each stage only when the previous one is solid.</p>
      </div></section>
      <section className="section"><div className="container" style={{display:'flex',justifyContent:'space-between',gap:24,flexWrap:'wrap',alignItems:'center'}}><h2 style={{fontSize:'1.5rem'}}>Want to talk it through?</h2><Link to="/contact" className="btn btn--primary">Start a Conversation</Link></div></section>
    </>
  )
}
