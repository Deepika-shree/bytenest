import { useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { articles, categories, type Article } from '../data'
import { useSeo, PageHead, TLink, CtaBand } from '../components/ui'
import { NotFound } from './Misc'

const fmt = (d: string) => new Date(d).toLocaleDateString('en-IN', { day: 'numeric', month: 'long', year: 'numeric' })
const isSample = (a: Article) => a.sample !== false

function Meta({ a }: { a: Article }) {
  return (
    <div className="meta">
      {isSample(a) && <span className="tag">Sample</span>}
      <span>{a.category}</span>
      {a.date && <span>{fmt(a.date)}</span>}
      {a.read && <span>{a.read}</span>}
    </div>
  )
}

export function Insights() {
  useSeo('Insights', 'Articles on web development, software engineering, automation and product development from ByteNest.')
  const [cat, setCat] = useState<string>('All')
  const list = articles.filter(a => cat === 'All' || a.category === cat)
  return (
    <>
      <PageHead eyebrow="Insights" title="Notes on building software that lasts." lead="Articles on web development, engineering and running a business with software. Entries marked Sample are previews and are not final published articles." />
      <section className="section"><div className="container">
        <div className="filters" role="group" aria-label="Filter by category">
          {['All', ...categories].map(c => <button key={c} aria-pressed={cat === c} onClick={() => setCat(c)}>{c}</button>)}
        </div>
        <div className="ins">
          {list.map((a, i) => (
            <article key={a.slug} className={`a${i + 1}`}>
              <Meta a={a} />
              <h3><Link to={`/insights/${a.slug}`}>{a.title}</Link></h3>
              <p className="ex">{a.excerpt}</p>
            </article>
          ))}
          {!list.length && <p className="muted">No articles in this category yet.</p>}
        </div>
      </div></section>
    </>
  )
}

export function ArticlePage() {
  const { slug } = useParams()
  const a = articles.find(x => x.slug === slug)
  useSeo(a ? `${isSample(a) ? 'Sample: ' : ''}${a.title}` : 'Article not found', a?.excerpt ?? 'Article not found.')
  if (!a) return <NotFound />
  return (
    <>
      <article className="section--tight"><div className="container article rise">
        <p className="eyebrow"><Link to="/insights" className="tlink">Insights</Link></p>
        <Meta a={a} />
        <h1>{a.title}</h1>
        {isSample(a) && <div className="notice" role="note" style={{ marginBottom: 24 }}>This is a sample article used to preview the Insights layout. It is not a final published article.</div>}
        {a.body.map((b, i) => <div key={i}>{b.h && <h2>{b.h}</h2>}<p>{b.p}</p></div>)}
        <TLink to="/insights">All articles</TLink>
      </div></article>
      <CtaBand />
    </>
  )
}
