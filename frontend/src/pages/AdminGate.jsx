import { lazy, Suspense, useEffect, useState } from 'react'

import { checkAdmin } from '../api.js'
import NotFound from './NotFound.jsx'

// Downloaded only after the server has confirmed an admin.
const AdminApp = lazy(() => import('../admin/AdminApp.jsx'))

export default function AdminGate() {
  const [admin, setAdmin] = useState(null) // null while asking

  useEffect(() => {
    const robots = document.createElement('meta')
    robots.name = 'robots'
    robots.content = 'noindex'
    document.head.append(robots)
    return () => robots.remove()
  }, [])

  useEffect(() => {
    checkAdmin().then(() => setAdmin(true), () => setAdmin(false))
  }, [])

  if (admin === null) return null
  if (!admin) return <NotFound />
  return <Suspense fallback={null}><AdminApp /></Suspense>
}
