import './GoogleButton.css'

export default function GoogleButton({ onClick, busy }) {
  return (
    <button type="button" className="btn btn-primary google-button" onClick={onClick} disabled={busy}>
      <svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true">
        <path fill="currentColor" d="M12 11v3.2h5.3c-.4 2-2.2 3.4-5.3 3.4a5.6 5.6 0 1 1 0-11.2c1.4 0 2.6.5 3.6 1.4l2.4-2.4A9 9 0 1 0 12 21c5.2 0 8.7-3.6 8.7-8.8 0-.4 0-.8-.1-1.2z" />
      </svg>
      Continue with Google
    </button>
  )
}
