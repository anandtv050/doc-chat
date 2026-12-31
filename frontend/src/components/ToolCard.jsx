import { Link } from 'react-router-dom'
import './ToolCard.css'

/** A card with `to` is live and clickable; without it the tool is shown as coming soon. */
export default function ToolCard({ icon, title, text, to }) {
  const content = (
    <>
      <div className="tool-top">
        <span className="tool-icon">{icon}</span>
        <span className="tool-badge">{to ? 'FREE TO TRY' : 'SOON'}</span>
      </div>
      <h2>{title}</h2>
      <p>{text}</p>
      {to && <span className="tool-start">Start →</span>}
    </>
  )
  return to
    ? <Link to={to} className="tool">{content}</Link>
    : <div className="tool tool-soon">{content}</div>
}
