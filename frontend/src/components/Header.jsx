import { useState } from 'react'
import { Link } from 'react-router-dom'

import { LOGIN_URL } from '../api.js'
import { useMe } from '../useMe.js'
import './Header.css'
import Wordmark from './Wordmark.jsx'

/** The one header used on every page. On phones the two page links move to the footer. */
export default function Header() {
  const { me, loading, signOut } = useMe()
  const free = me?.plan === 'free'
  const [signOutFailed, setSignOutFailed] = useState(false)

  function onSignOut() {
    setSignOutFailed(false)
    signOut().catch(() => setSignOutFailed(true))
  }

  return (
    <header className="header">
      <Wordmark />
      <nav className="header-nav">
        <Link className="header-extra" to="/how-it-works">How it works</Link>
        <Link className="header-extra" to="/how-it-works#pricing">Pricing</Link>
        {!loading && !me && <a href={LOGIN_URL}>Sign in</a>}
        {me && (
          <>
            {free && (
              <span className="header-counter header-extra mono">
                {me.questions_used >= 1 ? 'Free question used' : '1 free question'}
              </span>
            )}
            <details className="account">
              <summary aria-label="Account menu">
                <span className="avatar">{(me.name || me.email)[0].toUpperCase()}</span>
              </summary>
              <div className="account-menu">
                <p className="mono">{me.email}</p>
                <button type="button" className="link" onClick={onSignOut}>Sign out</button>
                {signOutFailed && <p role="alert">Could not sign out. Try again.</p>}
              </div>
            </details>
          </>
        )}
      </nav>
    </header>
  )
}
