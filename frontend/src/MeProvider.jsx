import { useCallback, useEffect, useMemo, useState } from 'react'

import * as api from './api.js'
import { clearPendingFile } from './pendingFile.js'
import { MeContext } from './useMe.js'

export default function MeProvider({ children }) {
  const [me, setMe] = useState(null)
  const [plans, setPlans] = useState([])
  const [loading, setLoading] = useState(true)
  const [session, setSession] = useState(0) // changes on sign out, so pages start over

  const refresh = useCallback(async () => {
    const next = await api.getSession()
    setMe(next)
    return next
  }, [])

  useEffect(() => {
    api.getSession().then(setMe, () => setMe(null)).finally(() => setLoading(false))
    api.getPlans().then(setPlans, () => {}) // without them the pages just leave prices out
  }, [])

  const signOut = useCallback(async () => {
    await api.logout() // if this fails we stay signed in, because the cookie is still there
    await clearPendingFile().catch(() => {})
    setMe(null)
    setSession((n) => n + 1)
  }, [])

  const value = useMemo(
    () => ({ me, plans, loading, session, setMe, refresh, signOut }),
    [me, plans, loading, session, refresh, signOut],
  )
  return <MeContext.Provider value={value}>{children}</MeContext.Provider>
}
