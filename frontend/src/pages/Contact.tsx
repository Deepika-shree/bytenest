import { useSeo, PageHead, ContactDetails } from '../components/ui'
import { ContactForm } from '../components/forms'

export default function Contact() {
  useSeo('Contact', 'Send a project enquiry to ByteNest Technologies, or contact us by email, phone, LinkedIn or GitHub.')
  return (
    <>
      <PageHead eyebrow="Contact" title="Tell us about your project." lead="A short description is enough to start. We reply with questions or a proposed next step." />
      <section className="section"><div className="container contact">
        <ContactForm />
        <div className="aside">
          <h2 style={{ fontSize: '1.25rem', marginBottom: 16 }}>Contact details</h2>
          <ContactDetails />
          <h2 style={{ fontSize: '1.25rem', margin: '32px 0 8px' }}>What happens next</h2>
          <p className="muted">Your enquiry is recorded and sent to the ByteNest team. We reply by email with questions or a proposed scope.</p>
        </div>
      </div></section>
    </>
  )
}
