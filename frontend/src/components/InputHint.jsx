import { count, outOfQuestions } from '../plans.js'

/** The line above the question box. */
export default function InputHint({ me, onUpgrade }) {
  if (!me) return null
  const free = me.plan === 'free'
  const limit = me.limits.questions
  if (outOfQuestions(me)) {
    return (
      <p className="input-used">
        {free ? "You've used your free question." : `You've used all ${count(limit, 'question')} for this period.`}
        {me.upgrade && <button type="button" onClick={onUpgrade}>Upgrade</button>}
      </p>
    )
  }
  return (
    <span className="input-hint mono">
      {free && limit !== null ? `${count(limit - me.questions_used, 'free question')} on this document` : 'Ask anything about this document'}
    </span>
  )
}
