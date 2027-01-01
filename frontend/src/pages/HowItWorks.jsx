import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'

import { OPEN_CONSENT, clarityId } from '../analytics.js'
import Faq from '../components/Faq.jsx'
import Footer from '../components/Footer.jsx'
import Header from '../components/Header.jsx'
import { HOW_IT_WORKS } from '../content/pages.js'
import { allowance, price, quota } from '../plans.js'
import { useMe } from '../useMe.js'
import './HowItWorks.css'

const details = (plan) => (plan.price_cents
  ? `${quota(plan)}, files up to ${plan.max_file_mb} MB. Cancel anytime. Coming soon.`
  : `${allowance(plan)}.`)

export default function HowItWorks() {
  const { plans } = useMe()
  const [analytics, setAnalytics] = useState(false) // known only in the browser
  useEffect(() => setAnalytics(Boolean(clarityId())), [])
  return (
    <>
      <Header />
      <main className="page prose">
        <h1 className="title">{HOW_IT_WORKS.h1}</h1>
        <p>Upload a PDF, wait while it is read, then ask a question. The answer comes only from your document.</p>

        <h2>Page citations</h2>
        <p>
          Every answer shows the page it came from, like <span className="page-example">p. 17</span>.
          Select it and the document opens on that page, so you can check the answer yourself.
        </p>

        <h2 id="privacy">Privacy</h2>
        <p>Your files are private to your account. Your documents are never used for training.</p>
        <p>Passages of your document that relate to your question are sent to Azure OpenAI to write the answer.</p>
        <p>We may review answers you rate (thumbs up or down) to improve the product.</p>
        <p>
          We use Microsoft Clarity to see how the site is used: pages visited, clicks, scrolling and replays of
          visits. Document content is masked, so your PDF, your questions, the answers, file names and your name
          and email are not recorded. Until you accept cookies, Clarity sets none. Microsoft’s handling of this
          data is described in its{' '}
          <a href="https://privacy.microsoft.com/privacystatement">privacy statement</a>.
        </p>
        {analytics && (
          <p>
            <button type="button" className="link" onClick={() => window.dispatchEvent(new Event(OPEN_CONSENT))}>
              Cookie settings
            </button>
          </p>
        )}

        <h2 id="pricing">Plans</h2>
        <div className="plans">
          {plans.map((plan) => (
            <section className="plan" key={plan.id}>
              <h3>{plan.name}</h3>
              <p className="plan-price">{price(plan)}{plan.price_cents > 0 && ' / month'}</p>
              <p>{details(plan)}</p>
            </section>
          ))}
        </div>
        <Faq faqs={HOW_IT_WORKS.faqs} />
        <p><Link to="/" className="link">Back to Home</Link></p>
      </main>
      <Footer guides />
    </>
  )
}
