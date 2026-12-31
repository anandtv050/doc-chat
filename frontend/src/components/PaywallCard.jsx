import { useState } from 'react'

import { UPGRADE_PLAN } from '../plans.js'
import './PaywallCard.css'

/** `question`: the one that is waiting. `documents`: opened by "New document". */
export default function PaywallCard({ question, documents, onClose }) {
  const [note, setNote] = useState('')
  return (
    <section className="paywall" aria-label="Upgrade">
      {question && (
        <>
          <p className="mono paywall-kicker">Your question is saved</p>
          <p className="paywall-question">“{question}”</p>
          <hr />
        </>
      )}
      {documents && <p className="mono paywall-kicker">The free plan covers one document</p>}
      <h2>Upgrade to keep asking</h2>
      <p className="paywall-text">
        {UPGRADE_PLAN.name} is ${UPGRADE_PLAN.price} a month. Unlimited questions, more documents. Cancel anytime.
      </p>
      <div className="paywall-actions">
        <button type="button" className="btn btn-quiet" onClick={onClose}>Not now</button>
        {/* Payments are not built yet. */}
        <button type="button" className="btn btn-primary" onClick={() => setNote('Payments are coming soon.')}>
          Upgrade to {UPGRADE_PLAN.name}
        </button>
      </div>
      <p className="paywall-note" role="status">{note}</p>
    </section>
  )
}
