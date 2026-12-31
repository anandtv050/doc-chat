import { Link } from 'react-router-dom'

import FileCard from '../../components/FileCard.jsx'
import GoogleButton from '../../components/GoogleButton.jsx'

export default function SignIn({ file, busy, onSignIn, onChange }) {
  return (
    <section className="card signin">
      {file && <FileCard file={file} onChange={onChange} />}
      <h1>One step and we'll start reading</h1>
      <p>Sign in so your file stays private to you. No card needed.</p>
      <GoogleButton onClick={onSignIn} busy={busy} />
      <p className="signin-legal">
        By continuing you accept the <Link to="/how-it-works#pricing">Terms</Link> and{' '}
        <Link to="/how-it-works#privacy">Privacy</Link> notes.
      </p>
    </section>
  )
}
