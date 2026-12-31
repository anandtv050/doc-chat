/** Words for the plan data the server sends (/plans and /me). A null limit means unlimited. */
export const count = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`
const amount = (n, word) => (n === null ? `unlimited ${word}s` : count(n, word))
const sentenceStart = (text) => text[0].toUpperCase() + text.slice(1)

export const price = (plan) => `$${plan.price_cents / 100}`

/** "1 document and 1 question" */
export const allowance = (plan) => `${amount(plan.documents, 'document')} and ${amount(plan.questions, 'question')}`

/** "300 questions and 20 documents a month" (paid plans) */
export function quota(plan) {
  const text = sentenceStart(`${amount(plan.questions, 'question')} and ${amount(plan.documents, 'document')}`)
  return plan.questions === null && plan.documents === null ? text : `${text} a month`
}

const reached = (limit, used) => limit !== null && used >= limit

export const outOfQuestions = (me) => Boolean(me) && reached(me.limits.questions, me.questions_used)
export const outOfDocuments = (me) => Boolean(me) && reached(me.limits.documents, me.documents_used)
