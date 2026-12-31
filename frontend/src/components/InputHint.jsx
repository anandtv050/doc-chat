import { outOfQuestions, planOf } from '../plans.js'

/** The line above the question box. */
export default function InputHint({ me, onUpgrade }) {
  if (outOfQuestions(me)) {
    return (
      <p className="input-used">
        You've used your free question.
        <button type="button" onClick={onUpgrade}>Upgrade</button>
      </p>
    )
  }
  const left = planOf(me).questions
  return <span className="input-hint mono">{left === 1 ? '1 free question on this document' : 'Ask anything about this document'}</span>
}
