import { Link } from 'react-router-dom'

import Header from '../components/Header.jsx'
import './HowItWorks.css'

export default function HowItWorks() {
  return (
    <>
      <Header>
        <Link to="/">Home</Link>
        <Link to="/pdf">Chat with PDF</Link>
      </Header>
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
          <section className="plan">
            <h3>Free</h3>
            <p className="plan-price">$0</p>
            <p>1 document and 1 question.</p>
          </section>
          <section className="plan">
            <h3>Pro</h3>
            <p className="plan-price">$5 / month</p>
            <p>Unlimited questions and more documents. Cancel anytime. Coming soon.</p>
          </section>
        </div>
        <p><Link to="/" className="link">Back to Home</Link></p>
      </main>
    </>
  )
}
