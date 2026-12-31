/** Every call to the backend goes through here. */
/* Sign-in is an httpOnly cookie set by the backend: scripts never see the token. */
export const LOGIN_URL = '/auth/google/login'

/** status is the HTTP status (0 = could not reach the server); detail is the API's error text. */
export class ApiError extends Error {
  constructor(status, detail) {
    super(typeof detail === 'string' ? detail : 'Something went wrong')
    this.status = status
    this.detail = detail
  }
}

async function request(path, options = {}) {
  let response
  try {
    response = await fetch(path, { ...options, credentials: 'include' })
  } catch {
    throw new ApiError(0, 'Could not reach the server. Check your connection and try again.')
  }
  if (response.ok) return response

  const body = await response.json().catch(() => ({}))
  throw new ApiError(response.status, body.detail)
}

export const json = async (path, options) => (await request(path, options)).json()

/** The signed-in user, or null. */
export const getSession = () => json('/auth/session')
export const getPlans = () => json('/plans')
/** Fails with 404 unless the signed-in user is an admin. */
export const checkAdmin = () => json('/api/3eye/me')
export const logout = () => request('/auth/logout', { method: 'POST' })
export const listDocuments = () => json('/documents')
export const getDocument = (id) => json(`/documents/${id}`)
export const getMessages = (id) => json(`/documents/${id}/messages`)
export const getDocumentFile = async (id) => (await request(`/documents/${id}/file`)).blob()

export function uploadDocument(file) {
  const form = new FormData()
  form.append('file', file)
  return json('/documents', { method: 'POST', body: form })
}

export const sendJson = (method, path, body) =>
  request(path, { method, headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) })

/** feedback: { rating: 1 | -1, reason?, comment? } */
export const setFeedback = (messageId, feedback) => sendJson('PUT', `/messages/${messageId}/feedback`, feedback)
export const clearFeedback = (messageId) => request(`/messages/${messageId}/feedback`, { method: 'DELETE' })
/** kind: 'citation_click' | 'copy'. Only for our numbers, so a failure is ignored. */
export const logEvent = (messageId, kind) =>
  sendJson('POST', `/messages/${messageId}/events`, { kind }).catch(() => {})

export const ask = (question, documentId) =>
  json('/ask', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, document_ids: [documentId] }),
  })
