import { Link } from 'react-router-dom'
import { useSeo, PageHead } from '../components/ui'
import { SITE } from '../config/site'

export function NotFound() {
  useSeo('Page not found', 'The page you requested does not exist.')
  return <PageHead eyebrow="404" title="Page not found." lead="The page may have moved. Use the navigation above, or return to the home page." />
}

type Sec = { h: string; p: string[]; list?: string[] }

const privacy: Sec[] = [
  { h: 'Who we are', p: [`This website is operated by ${SITE.name}, an emerging software company founded by ${SITE.founder} You can contact us at ${SITE.email}.`] },
  { h: 'What we collect and why', p: ['The information below is what the website actually collects today.'], list: [
    'Project enquiries: your name, email address, organisation (optional), the service you are interested in, a budget range, an optional subject and your project description. We use this to understand and reply to your enquiry.',
    'BizFlow early access: your email address only. We store it so we can contact you about BizFlow early access. BizFlow is still in development and joining the list is not a purchase or commitment.',
    'Community registration: your email address, together with a record that you agreed to receive community updates and when. We only intend to send community updates to people who have given this consent.',
    'Technical data: the time of each submission and a salted, one-way hash of your IP address, used to limit spam and repeated submissions. We do not store your raw IP address in our database, although server logs kept by our hosting provider may contain IP addresses.'] },
  { h: 'How emails are handled', p: [
    'When you submit an enquiry, a notification containing your enquiry is emailed to the ByteNest business inbox, and a short acknowledgement may be sent to the address you provided. When an administrator replies, the reply is sent from the ByteNest business address to the email address you submitted. Sign-ups for BizFlow and the community also generate a notification to the ByteNest inbox.',
    'Email is sent through an email service provider (currently Google\u2019s Gmail SMTP service), so those messages pass through that provider.'] },
  { h: 'Where data is stored and who can see it', p: ['Enquiries and sign-ups are stored in a database. Only authorised ByteNest administrators who sign in to the private admin area can view them, together with the conversation history for each enquiry.'] },
  { h: 'Retention and deletion', p: ['We do not yet run an automatic deletion schedule. We keep enquiries for as long as needed to respond and to keep sensible business records. You can ask us to delete or correct your data, or to withdraw your community consent, by emailing us.'] },
  { h: 'Cookies and third parties', p: [
    'The public pages do not use advertising or analytics cookies. The private admin area uses strictly necessary cookies to keep an administrator signed in.',
    'The website loads its fonts from Google Fonts, so your browser contacts Google\u2019s servers when you visit. Links to LinkedIn and GitHub lead to those services, which have their own policies.'] },
  { h: 'Changes', p: ['We may update this policy as the website changes. We do not claim any privacy or security certification.'] },
]

const terms: Sec[] = [
  { h: 'The website', p: ['The information on this website is general and provided for information only. Sending an enquiry does not create a contract or oblige either side to proceed.'] },
  { h: 'Projects and services', p: ['Paid work is governed by a separate written agreement that sets out the scope, deliverables, price, payment schedule, revisions, ownership of the work and support terms. Prices or timelines mentioned elsewhere are not binding until agreed in writing.'] },
  { h: 'BizFlow', p: ['BizFlow is a product in development. Registering for early access does not guarantee access, features or a release date, and is not a purchase.'] },
  { h: 'Community', p: ['Community registration records your interest and consent to receive community updates. You can withdraw consent at any time by contacting us.'] },
  { h: 'Sample content', p: ['Articles labelled Sample are previews for layout purposes and are not final published content.'] },
  { h: 'Acceptable use', p: ['Please do not submit false, abusive or automated bulk submissions. We use rate limits and spam checks and may block submissions that look abusive.'] },
  { h: 'Liability', p: ['The website is provided as is. Nothing in these terms limits any rights you have under applicable law.'] },
  { h: 'Company details', p: ['Details of the legal entity operating ByteNest will be added here when they are finalised.'] },
  { h: 'Contact', p: [`Questions about these terms: ${SITE.email}.`] },
]

export function Legal({ kind }: { kind: 'privacy' | 'terms' }) {
  const isPrivacy = kind === 'privacy'
  const title = isPrivacy ? 'Privacy policy' : 'Terms and conditions'
  useSeo(title, `${title} for ${SITE.name}. Draft pending legal review.`)
  const secs = isPrivacy ? privacy : terms
  return (
    <>
      <PageHead eyebrow="Legal" title={title} />
      <section className="section"><div className="container article">
        <div className="notice" role="note" style={{ marginBottom: 32 }}>Draft: this document describes how the website currently works and still needs legal review before launch.</div>
        {secs.map(s => (
          <section key={s.h}>
            <h2>{s.h}</h2>
            {s.p.map((t, i) => <p key={i}>{t}</p>)}
            {s.list && <ul className="plist" style={{ marginBottom: 24 }}>{s.list.map(l => <li key={l}>{l}</li>)}</ul>}
          </section>
        ))}
        <p>{isPrivacy ? <Link className="tlink" to="/terms">Terms and conditions</Link> : <Link className="tlink" to="/privacy">Privacy policy</Link>}</p>
      </div></section>
    </>
  )
}
