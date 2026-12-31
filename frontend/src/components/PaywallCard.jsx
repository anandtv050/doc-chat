import { useState } from 'react'

import { count, price, quota } from '../plans.js'
import { useMe } from '../useMe.js'
import './PaywallCard.css'

/** `question`: the one that is waiting. `documents`: opened by "New document". */
export default function PaywallCard({ question, documents, onClose }) {
  const [note, setNote] = useState('')
  const { me } = useMe()
  if (!me) return null
  const { upgrade } = me
  return (
    <section className="paywall" aria-label="Upgrade">
      {question && (
        <>
          <p className="mono paywall-kicker">Your question is saved</p>
          <p className="paywall-question">“{question}”</p>
          <hr />
        </>
      )}
      {documents && me.limits.documents !== null && (
        <p className="mono paywall-kicker">
          {me.plan === 'free' ? 'The free plan' : me.plan_name} covers {count(me.limits.documents, 'document')}
          {me.plan !== 'free' && ' a month'}
        </p>
      )}
      <h2>{upgrade ? 'Upgrade to keep asking' : "You've reached your plan's limit"}</h2>
      {upgrade && (
        <p className="paywall-text">
          {upgrade.name} is {price(upgrade)} a month. {quota(upgrade)}. Cancel anytime.
        </p>
      )}
      <div className="paywall-actions">
        <button type="button" className="btn btn-quiet" onClick={onClose}>Not now</button>
        {/* Payments are not built yet. */}
        {upgrade && (
          <button type="button" className="btn btn-primary" onClick={() => setNote('Payments are coming soon.')}>
            Upgrade to {upgrade.name}
          </button>
        )}
      </div>
      <p className="paywall-note" role="status">{note}</p>
    </section>
  )
}
