import { useSeo, PageHead } from '../components/ui'
import { EmailSignup } from '../components/forms'
const items = [['Developer networking','Meet other developers and students building things.'],['Project showcases','Share work in progress and finished projects.'],['Technical knowledge sharing','Short write-ups of what worked and what did not.'],['Hackathons and events','Announcements and small online or local events.'],['Collaboration opportunities','Find people to build with.'],['Learning resources','Curated guides and reading lists.']]
export default function Community() {
  useSeo('Community', 'ByteNest Community is a planned space for developers, students and entrepreneurs to connect and build together.')
  return (
    <>
      <PageHead eyebrow="Community" title="A place for developers to build together." lead="The community is in its earliest stage. For now, this is an invitation list; we will start small and grow with the people who join." />
      <section className="section"><div className="container contact">
        <div className="defs">{items.map(([t,d]) => <div key={t}><h3 style={{fontSize:'1.0625rem'}}>{t}</h3><p>{d}</p></div>)}</div>
        <div><h2 style={{ fontSize: '1.5rem', marginBottom: 20 }}>Join the community</h2><EmailSignup kind="community" label="Email address" /></div>
      </div></section>
    </>
  )
}
