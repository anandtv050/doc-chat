import { Link } from 'react-router-dom'

import { useFilePicker } from '../useFilePicker.js'
import GoogleButton from './GoogleButton.jsx'
import { PdfIcon } from './icons.jsx'
import './PickedBox.css'

function sizeText(bytes) {
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

/** The inside of the upload card for a signed-out user. Another PDF can replace the file. */
export default function PickedBox({ file, busy, onFile, onSignIn }) {
  const { over, error, open, dropProps, inputProps } = useFilePicker(onFile)
  return (
    <div className={over ? 'picked-box is-over' : 'picked-box'} {...dropProps}>
      {file && (
        // A button, so the file can be replaced by keyboard too.
        <button type="button" className="picked-file" onClick={open} title="Choose a different file">
          <span className="picked-name mono" data-clarity-mask="true"><PdfIcon />{file.name}</span>
          <span className="picked-size">{sizeText(file.size)}</span>
        </button>
      )}
      <GoogleButton onClick={onSignIn} busy={busy} />
      <p className="picked-legal">
        By continuing you agree to the <Link to="/how-it-works#pricing">Terms</Link> and{' '}
        <Link to="/how-it-works#privacy">Privacy Policy</Link>.
      </p>
      <p className="picked-error" role="alert">{error}</p>
      <input {...inputProps} />
    </div>
  )
}
