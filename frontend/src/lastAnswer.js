/** Remembers the last answer for this tab, so a reload does not lose it. */
const KEY = 'docchat_last_answer'

export const saveAnswer = (documentId, exchange) =>
  sessionStorage.setItem(KEY, JSON.stringify({ documentId, exchange }))

export const clearAnswer = () => sessionStorage.removeItem(KEY)

export function loadAnswer(documentId) {
  const saved = JSON.parse(sessionStorage.getItem(KEY) || 'null')
  return saved?.documentId === documentId ? saved.exchange : null
}
