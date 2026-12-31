import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'

import { planOf, UPGRADE_PLAN } from '../plans.js'
import { useMe } from '../useMe.js'
import './AccountMenu.css'
import UsageRow from './UsageRow.jsx'

/**
 * The avatar and its panel: who you are, what you have used, and the menu.
 * The workspace passes `onNewDocument` and `onUpgrade`.
 */
export default function AccountMenu({ onNewDocument, onUpgrade }) {
  const { me, signOut, refresh } = useMe()
  const [open, setOpen] = useState(false)
  const [note, setNote] = useState('')
  const root = useRef(null)
  const panel = useRef(null)
  const button = useRef(null)
  const plan = planOf(me)

  useEffect(() => {
    if (!open) return undefined
    panel.current.focus()
    refresh().catch(() => {}) // show current numbers
    const away = (e) => { if (!root.current.contains(e.target)) setOpen(false) }
    const escape = (e) => {
      if (e.key !== 'Escape') return
      setOpen(false)
      button.current.focus()
    }
    document.addEventListener('pointerdown', away)
    document.addEventListener('keydown', escape)
    return () => {
      document.removeEventListener('pointerdown', away)
      document.removeEventListener('keydown', escape)
    }
  }, [open, refresh])

  const run = (action) => () => { setOpen(false); action() }

  return (
    <div className="account" ref={root}>
      <button type="button" className="account-button" ref={button} aria-label="Account menu"
        aria-expanded={open} aria-haspopup="dialog" onClick={() => { setNote(''); setOpen(!open) }}>
        <span className="avatar">{(me.name || me.email)[0].toUpperCase()}</span>
      </button>
      {open && (
        <div className="account-panel" ref={panel} tabIndex={-1} role="dialog" aria-label="Account">
          <div className="account-who">
            <p className="account-name">{me.name}</p>
            <p className="account-email">{me.email}</p>
            <span className="plan-badge mono">{plan.name}</span>
          </div>
          <div className="account-usage">
            <h2>Usage</h2>
            <UsageRow label="Questions" used={me.questions_used} limit={me.limits?.questions} />
            <UsageRow label="Documents" used={me.documents_used} limit={me.limits?.documents} />
            {me.plan === 'free' && (
              <button type="button" className="btn btn-primary"
                onClick={onUpgrade ? run(onUpgrade) : () => setNote('Payments are coming soon.')}>
                Upgrade to {UPGRADE_PLAN.name}
              </button>
            )}
            {note && <p className="account-note" role="status">{note}</p>}
          </div>
          <div className="account-items">
            {onNewDocument && <button type="button" onClick={run(onNewDocument)}>New document</button>}
            <Link to="/how-it-works" onClick={() => setOpen(false)}>How it works</Link>
            <button type="button" onClick={() => signOut().catch(() => setNote('Could not sign out. Try again.'))}>Sign out</button>
          </div>
        </div>
      )}
    </div>
  )
}
