export const usd = (value, digits = 4) => (value === null || value === undefined ? '—' : `$${Number(value).toFixed(digits)}`)
export const day = (value) => (value ? new Date(value).toLocaleDateString('en-CA') : '—')
export const when = (value) => (value
  ? new Date(value).toLocaleString('en-CA', { dateStyle: 'short', timeStyle: 'short', hour12: false })
  : '—')
export const size = (bytes) => (bytes === null || bytes === undefined ? '—' : `${(bytes / 1024 / 1024).toFixed(1)} MB`)
export const orDash = (value) => (value === null || value === undefined || value === '' ? '—' : value)
