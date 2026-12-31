import Wordmark from '../components/Wordmark.jsx'
import { useMe } from '../useMe.js'

export default function Suspended() {
  const { signOut } = useMe()
  return (
    <main className="page">
      <p><Wordmark /></p>
      <h1 className="title">Your account is suspended</h1>
      <p className="fine">
        <button type="button" className="btn" onClick={() => signOut().catch(() => {})}>Sign out</button>
      </p>
    </main>
  )
}
