import { Link } from 'react-router-dom'

import { LOGIN_URL } from '../api.js'
import { count, outOfQuestions } from '../plans.js'
import { useMe } from '../useMe.js'
import AccountMenu from './AccountMenu.jsx'
import FileName from './FileName.jsx'
import './Header.css'
import Wordmark from './Wordmark.jsx'

/**
 * The one header used on every page. With `workspace` ({ name, pages, onNewDocument, onUpgrade })
 * it shows the open document instead of the page links.
 */
export default function Header({ workspace }) {
  const { me, loading } = useMe()
  const free = me?.plan === 'free' && me.limits.questions !== null
  const used = outOfQuestions(me)

  return (
    <header className={workspace ? 'header is-workspace' : 'header'}>
      <Wordmark />
      {workspace && <FileName name={workspace.name} pages={workspace.pages} />}
      <nav className="header-nav">
        {!workspace && (
          <>
            <Link className="header-extra" to="/how-it-works">How it works</Link>
            <Link className="header-extra" to="/how-it-works#pricing">Pricing</Link>
          </>
        )}
        {!loading && !me && <a href={LOGIN_URL}>Sign in</a>}
        {free && (
          <span className="header-counter header-extra mono">
            {used ? 'Free question used' : count(me.limits.questions - me.questions_used, 'free question')}
          </span>
        )}
        {me && <AccountMenu onNewDocument={workspace?.onNewDocument} onUpgrade={workspace?.onUpgrade} />}
      </nav>
    </header>
  )
}
