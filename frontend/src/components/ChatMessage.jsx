import './ChatMessage.css'
import PageChip from './PageChip.jsx'

/** One question and its answer. `answer` is missing while we wait for it. */
export default function ChatMessage({ question, answer, pages = [], onPage }) {
  return (
    <div className="message" aria-live="polite">
      <p className="message-question">{question}</p>
      {answer === undefined ? (
        <p className="message-waiting mono">finding the page…</p>
      ) : (
        <>
          <p className="message-answer">{answer}</p>
          {pages.length > 0 && (
            <div className="message-pages">
              {pages.map((page) => <PageChip key={page} page={page} onClick={onPage} />)}
              <span className="mono">opened on the right</span>
            </div>
          )}
        </>
      )}
    </div>
  )
}
