import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'

import { useMe } from '../useMe.js'
import './AccountMenu.css'

/** The avatar and its menu. In the workspace it offers "New document" and "How it works". */
export default function AccountMenu({ onNewDocument }) {
  const { me, signOut } = useMe()
  const [failed, setFailed] = useState(false)
  const menu = useRef(null)
  const close = () => { menu.current.open = false }

  // <details> stays open by itself: close it on a click elsewhere or Escape.
  useEffect(() => {
    const away = (e) => { if (!menu.current.contains(e.target)) close() }
    const escape = (e) => { if (e.key === 'Escape') close() }
    document.addEventListener('pointerdown', away)
    document.addEventListener('keydown', escape)
    return () => {
      document.removeEventListener('pointerdown', away)
      document.removeEventListener('keydown', escape)
    }
  }, [])

  function onSignOut() {
    setFailed(false)
    signOut().catch(() => setFailed(true))
  }

  return (
    <details className="account" ref={menu}>
      <summary aria-label="Account menu">
        <span className="avatar" title={me.email}>{(me.name || me.email)[0].toUpperCase()}</span>
      </summary>
      <div className="account-menu">
        {onNewDocument && (
          <>
            <button type="button" onClick={() => { close(); onNewDocument() }}>New document</button>
            <Link to="/how-it-works">How it works</Link>
          </>
        )}
        <button type="button" onClick={onSignOut}>Sign out</button>
        {failed && <p role="alert">Could not sign out. Try again.</p>}
      </div>
    </details>
  )
}
