import { logEvent } from '../api.js'
import { stripCitations } from '../stripCitations.js'
import './ChatMessage.css'
import Feedback from './Feedback.jsx'
import PageChip from './PageChip.jsx'

/** One message. An assistant message without `text` is the answer we are waiting for. */
export default function ChatMessage({ id, role, text, pages = [], my_rating: myRating, onPage }) {
  if (role === 'user') return <p className="message message-question" data-clarity-mask="true">{text}</p>
  if (text === undefined) {
    return (
      <p className="message message-waiting">
        Reading the document
        <span className="dots" aria-hidden="true"><span>.</span><span>.</span><span>.</span></span>
      </p>
    )
  }
  function openPage(page) {
    if (id) logEvent(id, 'citation_click')
    onPage(page, pages)
  }

  return (
    <div className="message" data-clarity-mask="true">
      <p className="message-answer" onCopy={() => id && logEvent(id, 'copy')}>
        {stripCitations(text)}
        {pages.map((page) => <PageChip key={page} page={page} onClick={() => openPage(page)} />)}
      </p>
      {id && <Feedback messageId={id} initial={myRating} />}
    </div>
  )
}
