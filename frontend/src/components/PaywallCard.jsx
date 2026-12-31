import { useState } from 'react'

import './PaywallCard.css'

export default function PaywallCard({ question, onClose }) {
  const [note, setNote] = useState('')
  return (
    <section className="paywall" aria-label="Upgrade">
      <p className="mono paywall-kicker">Your question is saved</p>
      <p className="paywall-question">“{question}”</p>
      <hr />
      <h2>Keep asking for $5 a month</h2>
      <p className="paywall-text">Unlimited questions, more documents. Cancel anytime.</p>
      <div className="paywall-actions">
        <button type="button" className="btn btn-quiet" onClick={onClose}>Not now</button>
        {/* Payments are not built yet. */}
        <button type="button" className="btn btn-primary" onClick={() => setNote('Payments are coming soon.')}>
          Continue · $5
        </button>
      </div>
      <p className="paywall-note" role="status">{note}</p>
    </section>
  )
}
