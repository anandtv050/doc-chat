import { stripCitations } from '../stripCitations.js'
import './ChatMessage.css'
import PageChip from './PageChip.jsx'

/** One message. An assistant message without `text` is the answer we are waiting for. */
export default function ChatMessage({ role, text, pages = [], onPage }) {
  if (role === 'user') return <p className="message message-question">{text}</p>
  if (text === undefined) {
    return (
      <p className="message message-waiting">
        Reading the document
        <span className="dots" aria-hidden="true"><span>.</span><span>.</span><span>.</span></span>
      </p>
    )
  }
  return (
    <p className="message message-answer">
      {stripCitations(text)}
      {pages.map((page) => <PageChip key={page} page={page} onClick={() => onPage(page, pages)} />)}
    </p>
  )
}
