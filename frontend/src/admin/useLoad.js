import { useCallback, useEffect, useState } from 'react'

import { get } from './api.js'

/** Loads an admin endpoint again whenever its path or parameters change. */
export function useLoad(path, params = {}) {
  const key = JSON.stringify([path, params])
  const [state, setState] = useState({ data: null, error: '' })
  const [version, setVersion] = useState(0)

  useEffect(() => {
    let current = true // an older, slower answer must not overwrite a newer one
    get(...JSON.parse(key)).then(
      (data) => current && setState({ data, error: '' }),
      (error) => current && setState({ data: null, error: error.message }),
    )
    return () => { current = false }
  }, [key, version])

  const reload = useCallback(() => setVersion((n) => n + 1), [])
  return { ...state, reload }
}
