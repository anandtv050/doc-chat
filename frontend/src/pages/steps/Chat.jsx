import { useState } from 'react'

import ChatInput from '../../components/ChatInput.jsx'
import ChatMessage from '../../components/ChatMessage.jsx'
import PaywallCard from '../../components/PaywallCard.jsx'
import SuggestedQuestions from '../../components/SuggestedQuestions.jsx'

/** The ready, answer and paywall steps: messages, then the input pinned under them. */
export default function Chat({ doc, exchange, busy, hint, onAsk, onPage, lockedQuestion, onNotNow, upgrade, onCloseUpgrade }) {
  const [draft, setDraft] = useState('')

  async function send(question) {
    setDraft('')
    const result = await onAsk(question)
    if (!result) return setDraft(question) // not answered: keep what was typed
    if (result.pages.length) onPage(result.pages[0])
  }

  return (
    <>
      <div className="chat-scroll">
        {exchange ? (
          <ChatMessage {...exchange} onPage={onPage} />
        ) : (
          <>
            <p className="ready-line">Ask anything about this document.</p>
            <SuggestedQuestions questions={doc.suggested_questions} onPick={send} disabled={busy} />
          </>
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
