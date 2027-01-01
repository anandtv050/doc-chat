import { useEffect, useState } from 'react'
import { Link, useLocation } from 'react-router-dom'

import { OPEN_CONSENT, clarityId, saveConsent, startClarity, storedConsent } from '../analytics.js'
import './ConsentBanner.css'

/** Starts Clarity (consent denied until accepted) and asks about its cookies. */
export default function ConsentBanner() {
  const { pathname } = useLocation()
  const [open, setOpen] = useState(false)
  const admin = pathname.startsWith('/3eye')

  useEffect(() => {
    if (admin || !clarityId()) return undefined
    startClarity()
    if (!storedConsent()) setOpen(true)
    const reopen = () => setOpen(true)
    window.addEventListener(OPEN_CONSENT, reopen)
    return () => window.removeEventListener(OPEN_CONSENT, reopen)
  }, [admin])

  function choose(choice) {
    saveConsent(choice)
    setOpen(false)
  }

  if (!open || admin) return null
  return (
    <section className="consent" aria-label="Cookies">
      <p>
        We use Microsoft Clarity to see how pages are used. Your documents are masked.{' '}
        <Link to="/how-it-works#privacy">Privacy</Link>
      </p>
      <div className="consent-actions">
        <button type="button" className="btn" onClick={() => choose('denied')}>Decline</button>
        <button type="button" className="btn" onClick={() => choose('granted')}>Accept cookies</button>
      </div>
    </section>
  )
}
