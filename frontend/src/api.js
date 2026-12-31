/** Every call to the backend goes through here. */
const TOKEN_KEY = 'docchat_token'

export const getToken = () => sessionStorage.getItem(TOKEN_KEY)
export const clearToken = () => sessionStorage.removeItem(TOKEN_KEY)
export const LOGIN_URL = '/auth/google/login'

/** After Google login the backend sends us to /pdf#token=... : store it and clean the address bar. */
export function takeTokenFromUrl() {
  const token = new URLSearchParams(window.location.hash.slice(1)).get('token')
  if (!token) return
  sessionStorage.setItem(TOKEN_KEY, token)
  window.history.replaceState(null, '', window.location.pathname + window.location.search)
}

/** status is the HTTP status (0 = could not reach the server); detail is the API's error text. */
export class ApiError extends Error {
  constructor(status, detail) {
    super(typeof detail === 'string' ? detail : 'Something went wrong')
    this.status = status
    this.detail = detail
  }
}

async function request(path, options = {}) {
  const headers = { ...options.headers }
  const token = getToken()
  if (token) headers.Authorization = `Bearer ${token}`

  let response
  try {
    response = await fetch(path, { ...options, headers })
  } catch {
    throw new ApiError(0, 'Could not reach the server. Check your connection and try again.')
  }
  if (response.ok) return response

  if (response.status === 401) clearToken() // expired: the page goes back to sign-in
  const body = await response.json().catch(() => ({}))
  throw new ApiError(response.status, body.detail)
}

const json = async (path, options) => (await request(path, options)).json()

export const getMe = () => json('/me')
export const listDocuments = () => json('/documents')
export const getDocument = (id) => json(`/documents/${id}`)
export const getDocumentFile = async (id) => (await request(`/documents/${id}/file`)).blob()

export function uploadDocument(file) {
  const form = new FormData()
  form.append('file', file)
  return json('/documents', { method: 'POST', body: form })
}

export const ask = (question, documentId) =>
  json('/ask', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ question, document_ids: [documentId] }),
  })
