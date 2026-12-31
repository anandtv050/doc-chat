import { Link } from 'react-router-dom'

import Header from '../components/Header.jsx'
import { allowance, PLANS } from '../plans.js'
import './HowItWorks.css'

const DETAILS = {
  free: `${allowance(PLANS.free)}.`,
  plus: 'Unlimited questions and more documents. Cancel anytime. Coming soon.',
  pro: 'Details coming soon.',
}

export default function HowItWorks() {
  return (
    <>
      <Header />
      <main className="page prose">
        <h1 className="title">How docchat works</h1>
        <p>Upload a PDF, wait while it is read, then ask a question. The answer comes only from your document.</p>

        <h2>Page citations</h2>
        <p>
          Every answer shows the page it came from, like <span className="page-example">p. 17</span>.
          Select it and the document opens on that page, so you can check the answer yourself.
        </p>

        <h2 id="privacy">Privacy</h2>
        <p>Your files are private to your account. Your documents are never used for training.</p>

        <h2 id="pricing">Plans</h2>
        <div className="plans">
          {Object.entries(PLANS).map(([id, plan]) => (
            <section className="plan" key={id}>
              <h3>{plan.name}</h3>
              <p className="plan-price">{plan.price ? `$${plan.price} / month` : '$0'}</p>
              <p>{DETAILS[id]}</p>
            </section>
          ))}
        </div>
        <p><Link to="/" className="link">Back to Home</Link></p>
      </main>
    </>
  )
}
