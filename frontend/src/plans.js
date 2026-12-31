/** The plans. Keep in step with app/core/plans.py. null means unlimited. No payments yet. */
export const PLANS = {
  free: { name: 'Free', price: 0, documents: 1, questions: 1 },
  plus: { name: 'Plus', price: 5, documents: null, questions: null },
  pro: { name: 'Pro', price: 12, documents: null, questions: null },
}

export const UPGRADE_PLAN = PLANS.plus
export const planOf = (me) => PLANS[me?.plan] || PLANS.free

/** True when the user's plan allows no further question. */
export function outOfQuestions(me) {
  const limit = planOf(me).questions
  return Boolean(me) && limit !== null && me.questions_used >= limit
}

/** "1 document and 1 question" */
export function allowance(plan) {
  const count = (n, word) => `${n} ${word}${n === 1 ? '' : 's'}`
  return `${count(plan.documents, 'document')} and ${count(plan.questions, 'question')}`
}
