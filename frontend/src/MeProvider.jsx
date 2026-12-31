import { useCallback, useEffect, useMemo, useState } from 'react'

import * as api from './api.js'
import { clearAnswer } from './lastAnswer.js'
import { clearPendingFile } from './pendingFile.js'
import { MeContext } from './useMe.js'

export default function MeProvider({ children }) {
  const [me, setMe] = useState(api.getToken() ? undefined : null)
  const [session, setSession] = useState(0) // changes on sign out, so pages start over

  const refresh = useCallback(async () => {
    const next = await api.getMe()
    setMe(next)
    return next
  }, [])

  useEffect(() => {
    if (api.getToken()) api.getMe().then(setMe, () => setMe(null))
  }, [])

  const signOut = useCallback(async () => {
    api.clearToken()
    clearAnswer()
    await clearPendingFile().catch(() => {})
    setMe(null)
    setSession((n) => n + 1)
  }, [])

  const value = useMemo(() => ({ me, setMe, refresh, signOut, session }), [me, refresh, signOut, session])
  return <MeContext.Provider value={value}>{children}</MeContext.Provider>
}
