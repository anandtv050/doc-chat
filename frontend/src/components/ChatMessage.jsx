import { stripCitations } from '../stripCitations.js'
import './ChatMessage.css'
import PageChip from './PageChip.jsx'

/** One question and its answer. `answer` is missing while we wait for it. */
export default function ChatMessage({ question, answer, pages = [], onPage }) {
  return (
    <div className="message" aria-live="polite">
      <p className="message-question">{question}</p>
      {answer === undefined ? (
        <p className="message-waiting">
          Reading the document
          <span className="dots" aria-hidden="true"><span>.</span><span>.</span><span>.</span></span>
        </p>
      ) : (
        <p className="message-answer">
          {stripCitations(answer)}
          {pages.map((page) => <PageChip key={page} page={page} onClick={onPage} />)}
        </p>
      )}
    </div>
  )
}
