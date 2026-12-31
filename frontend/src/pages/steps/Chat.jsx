import { useEffect, useRef, useState } from 'react'

import ChatInput from '../../components/ChatInput.jsx'
import ChatMessage from '../../components/ChatMessage.jsx'
import FileName from '../../components/FileName.jsx'
import PaywallCard from '../../components/PaywallCard.jsx'
import SuggestedQuestions from '../../components/SuggestedQuestions.jsx'

/** The ready, answer and paywall steps: messages, then the input pinned under them. */
export default function Chat({
  doc, messages, canAsk, busy, hint, onAsk, onPage, lockedQuestion, onNotNow, upgrade, onCloseUpgrade,
}) {
  const [draft, setDraft] = useState('')
  const scroller = useRef(null)

  // Keep the newest message in view.
  useEffect(() => {
    scroller.current.scrollTop = scroller.current.scrollHeight
  }, [messages])

  async function send(question) {
    setDraft('')
    const result = await onAsk(question)
    if (!result) return setDraft(question) // not answered: keep what was typed
    if (result.pages.length) onPage(result.pages[0], result.pages)
  }

  return (
    <>
      <div className="chat-scroll" ref={scroller} aria-live="polite">
        {messages.map((message, i) => <ChatMessage key={i} {...message} onPage={onPage} />)}
        {messages.length === 0 && (
          <div className="chat-empty">
            <FileName name={doc.file_name} />
            <p className="ready-line">Ask anything about this document.</p>
            {canAsk && <SuggestedQuestions questions={doc.suggested_questions} onPick={send} disabled={busy} />}
          </div>
        )}
      </div>
      <div className="chat-foot">
        {upgrade && <PaywallCard documents={upgrade === 'documents'} onClose={onCloseUpgrade} />}
        {!upgrade && lockedQuestion && <PaywallCard question={lockedQuestion} onClose={onNotNow} />}
        {!upgrade && !lockedQuestion && (
          <ChatInput value={draft} onChange={setDraft} onSend={send} busy={busy} hint={hint} />
        )}
      </div>
    </>
  )
}
