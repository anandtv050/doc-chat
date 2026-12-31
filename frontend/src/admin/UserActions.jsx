import { useState } from 'react'

import { post } from './api.js'
import ConfirmDialog from './ConfirmDialog.jsx'

/** The buttons on a user's page. Each asks before it acts, and is recorded in the audit log. */
export default function UserActions({ user, plan, onDone }) {
  const [asking, setAsking] = useState(null) // 'plan' | 'renew' | 'reset' | 'block'
  const [choice, setChoice] = useState(plan.id)
  const blocked = user.status === 'blocked'
  const path = `/users/${user.id}`
  const act = (action, body) => async () => {
    await post(`${path}/${action}`, body)
    onDone()
  }

  const dialogs = {
    plan: {
      title: 'Change plan', confirm: 'Change plan', run: act('plan', { plan: choice }),
      body: (
        <>
          <p>{user.email} is on {plan.name}. A paid plan starts today as a manual subscription for one month; Free cancels the active one.</p>
          <p>
            <select value={choice} onChange={(e) => setChoice(e.target.value)} aria-label="New plan">
              <option value="free">Free</option><option value="plus">Plus</option><option value="pro">Pro</option>
            </select>
          </p>
        </>
      ),
    },
    renew: {
      title: 'Renew period', confirm: 'Renew', run: act('renew'),
      body: <p>Start a new {plan.name} period today, ending in one month. Questions and uploads start again at zero.</p>,
    },
    reset: {
      title: 'Reset usage', confirm: 'Reset usage', run: act('reset-usage'),
      body: <p>Set this period's questions and uploads for {user.email} back to zero.</p>,
    },
    block: {
      title: blocked ? 'Unblock user' : 'Block user', confirm: blocked ? 'Unblock' : 'Block', run: act('block', { blocked: !blocked }),
      body: <p>{blocked ? `${user.email} will be able to use docchat again.` : `${user.email} will see "Your account is suspended" and can do nothing else.`}</p>,
    },
  }
  const open = dialogs[asking]

  return (
    <div className="toolbar">
      <button type="button" className="btn" onClick={() => { setChoice(plan.id); setAsking('plan') }}>Change plan</button>
      <button type="button" className="btn" disabled={plan.id === 'free'} onClick={() => setAsking('renew')}>Renew period</button>
      <button type="button" className="btn" onClick={() => setAsking('reset')}>Reset usage</button>
      <button type="button" className="btn" onClick={() => setAsking('block')}>{blocked ? 'Unblock' : 'Block'}</button>
      {open && (
        <ConfirmDialog title={open.title} confirm={open.confirm} run={open.run} onClose={() => setAsking(null)}>
          {open.body}
        </ConfirmDialog>
      )}
    </div>
  )
}
