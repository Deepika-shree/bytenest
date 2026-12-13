export type Service = { id: string; title: string; icon: 'globe'|'app'|'ai'|'design'|'support'; short: string; items: string[]; blurb: string }
export const services: Service[] = [
  { id: 'web', title: 'Web Development', icon: 'globe', short: 'Business websites, portfolios, landing pages and online stores that load fast and are easy to maintain.', blurb: 'Websites that represent your organisation clearly and are simple to keep up to date.', items: ['Business websites', 'Portfolio websites', 'Landing pages', 'E-commerce websites'] },
  { id: 'software', title: 'Custom Software', icon: 'app', short: 'Web applications, dashboards and management systems built around how your team actually works.', blurb: 'Software shaped around your workflow, not the other way round.', items: ['Web applications', 'Business dashboards', 'Management systems', 'Database-driven applications'] },
  { id: 'ai', title: 'AI and Automation', icon: 'ai', short: 'Targeted automation and AI integration for repetitive tasks, documents and customer queries.', blurb: 'Automation applied where it removes real manual work.', items: ['AI integrations', 'Workflow automation', 'Intelligent document processing', 'Customer support automation'] },
  { id: 'design', title: 'UI/UX and Digital Products', icon: 'design', short: 'Interface design, prototypes and responsive layouts for products at every stage.', blurb: 'Clear interfaces, tested as prototypes before they are built.', items: ['Interface design', 'Wireframing', 'Prototyping', 'Responsive design'] },
  { id: 'support', title: 'Maintenance and Support', icon: 'support', short: 'Updates, fixes and performance work after launch.', blurb: 'Ongoing care so what we build keeps working.', items: ['Website updates', 'Bug fixes', 'Performance improvements', 'Technical support'] },
]
export const process = [
  { n: '01', t: 'Discover', d: 'Understand the problem, the people using the product and the business requirements.' },
  { n: '02', t: 'Design', d: 'Define a clear solution and user experience before writing production code.' },
  { n: '03', t: 'Build', d: 'Implement in small increments, test as we go and share progress.' },
  { n: '04', t: 'Deliver', d: 'Launch, document, support and improve after release.' },
]
export const differentiators = [
  ['Direct founder communication', 'You speak to the person building your project, not an account manager.'],
  ['Practical engineering', 'We choose the simplest approach that solves the problem reliably.'],
  ['Built to grow', 'Sensible foundations, so features can be added later without starting over.'],
  ['Transparent process', 'Written scope, agreed milestones and regular progress updates.'],
  ['Long-term support', 'Maintenance agreements so the work does not end at launch.'],
]
export const budgets = ['Not sure yet', 'Under ₹10,000', '₹10,000 – ₹25,000', '₹25,000 – ₹50,000', '₹50,000 and above']
export const categories = ['Web Development', 'Software Engineering', 'AI and Automation', 'Product Development', 'Technology for Businesses'] as const
// To publish a real article: add an entry with `sample: false` and optionally `date` (YYYY-MM-DD) and `read` (e.g. '4 min read').
// Entries without `sample: false` are labelled "Sample" on cards and article pages. Dates are shown only when provided.
export type Article = { slug: string; title: string; category: typeof categories[number]; excerpt: string; body: { h?: string; p: string }[]; sample?: boolean; date?: string; read?: string }
export const articles: Article[] = [
  { slug: 'why-small-businesses-lose-enquiries', title: 'Why small businesses lose enquiries, and what to track instead', category: 'Technology for Businesses', excerpt: 'Enquiries arrive through calls, messages and forms. Without one place to record them, follow-ups quietly disappear.', body: [
    { h: 'The usual failure point', p: 'Most small businesses do not lose customers at the first reply. They lose them in the days after, when nobody remembers who was promised a call back.' },
    { h: 'What to record', p: 'A name, the channel the enquiry came from, what the person asked for, a status and a next follow-up date are enough to start.' },
    { h: 'Keep it simple', p: 'A shared sheet is a legitimate starting point. Move to dedicated software when the sheet becomes the bottleneck.' } ] },
  { slug: 'choosing-a-stack-for-an-mvp', title: 'Choosing a technology stack for a first release', category: 'Product Development', excerpt: 'A first release should be easy to change. How to weigh familiarity, hosting cost and long-term maintenance.', body: [
    { h: 'Start from constraints', p: 'Team size, budget and time to first user matter more than which framework is currently popular.' },
    { h: 'Prefer boring parts', p: 'Established databases and well-documented frameworks reduce the number of surprises after launch.' } ] },
  { slug: 'fast-websites-without-heavy-tooling', title: 'Fast websites without heavy tooling', category: 'Web Development', excerpt: 'Image sizing, font loading and fewer dependencies account for most real-world speed gains.', body: [
    { h: 'Images first', p: 'Serve images at the size they are displayed, in modern formats, and load below-the-fold images lazily.' },
    { h: 'Audit dependencies', p: 'Every library ships code to the browser. Keep the ones that earn their place.' } ] },
  { slug: 'where-automation-helps', title: 'Where automation helps, and where it does not', category: 'AI and Automation', excerpt: 'Repetitive, rule-based work is a good fit. Judgement-heavy decisions usually need a person in the loop.', body: [
    { h: 'Good candidates', p: 'Copying data between systems, generating recurring reports and sorting incoming documents are common first projects.' } ] },
  { slug: 'writing-maintainable-react', title: 'Writing React that is still readable in a year', category: 'Software Engineering', excerpt: 'Small components, a single source for data and consistent naming do more than clever abstractions.', body: [
    { h: 'Keep data in one place', p: 'Content such as service lists should live in a data file, so changing it does not mean editing several components.' } ] },
]
