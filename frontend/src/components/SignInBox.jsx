import { Link } from 'react-router-dom'

import { useFilePicker } from '../useFilePicker.js'
import GoogleButton from './GoogleButton.jsx'
import './SignInBox.css'

function sizeText(bytes) {
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

/** The inside of the upload card for a signed-out user. Another PDF can be dropped on it. */
export default function SignInBox({ file, busy, onFile, onSignIn }) {
  const { over, error, open, dropProps, inputProps } = useFilePicker(onFile)
  return (
    <div className={over ? 'signin-box is-over' : 'signin-box'} {...dropProps}>
      {file && (
        // Looks like plain text; it is a button so the file can be replaced by keyboard too.
        <button type="button" className="signin-file mono" onClick={open} title="Choose a different file">
          {file.name} · {sizeText(file.size)}
        </button>
      )}
      <GoogleButton onClick={onSignIn} busy={busy} />
      <p className="signin-legal">
        By continuing you agree to the <Link to="/how-it-works#pricing">Terms</Link> and{' '}
        <Link to="/how-it-works#privacy">Privacy Policy</Link>.
      </p>
      <p className="signin-error" role="alert">{error}</p>
      <input {...inputProps} />
    </div>
  )
}
