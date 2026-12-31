import { Link } from 'react-router-dom'
import './ToolCard.css'

/** A card with `to` is live and clickable; without it the tool is shown as coming soon. */
export default function ToolCard({ icon, title, text, to }) {
  const content = (
    <>
      <div className="tool-top">
        <span className="tool-icon">{icon}</span>
        {/* Screen readers get "coming soon" below instead of the short badge. */}
        <span className="tool-badge" aria-hidden={!to}>{to ? 'FREE TO TRY' : 'SOON'}</span>
      </div>
      <h2>{title}</h2>
      <p>{text}</p>
      {!to && <span className="sr-only">Coming soon</span>}
      {to && <span className="tool-start">Start →</span>}
    </>
  )
  return to
    ? <Link to={to} className="tool">{content}</Link>
    : <div className="tool tool-soon" aria-disabled="true">{content}</div>
}
