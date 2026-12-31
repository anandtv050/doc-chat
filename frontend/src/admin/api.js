import { json, sendJson } from '../api.js'

const query = (params) => {
  const set = Object.entries(params).filter(([, value]) => value !== '' && value !== undefined)
  return set.length ? `?${new URLSearchParams(set)}` : ''
}

export const get = (path, params = {}) => json(`/api/3eye${path}${query(params)}`)
export const post = async (path, body = {}) => (await sendJson('POST', `/api/3eye${path}`, body)).json()
