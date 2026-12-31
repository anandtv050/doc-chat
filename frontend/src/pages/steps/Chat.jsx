import { useState } from 'react'

import ChatInput from '../../components/ChatInput.jsx'
import ChatMessage from '../../components/ChatMessage.jsx'
import PaywallCard from '../../components/PaywallCard.jsx'
import SuggestedQuestions from '../../components/SuggestedQuestions.jsx'

/** The ready, answer and paywall steps: messages, then the input pinned under them. */
export default function Chat({ doc, exchange, busy, inputLabel, onAsk, onPage, lockedQuestion, onNotNow, upgrade, onCloseUpgrade }) {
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
            <h1>Ready. What would you like to know?</h1>
            {doc.suggested_questions?.length ? (
              <>
                <p className="hint">Pick one to start, or type your own below.</p>
                <SuggestedQuestions questions={doc.suggested_questions} onPick={send} disabled={busy} />
              </>
            ) : (
              <p className="hint">Type your question below.</p>
            )}
          </>
        )}
      </div>
      <div className="chat-foot">
        {upgrade && <PaywallCard onClose={onCloseUpgrade} />}
        {!upgrade && lockedQuestion && <PaywallCard question={lockedQuestion} onClose={onNotNow} />}
        {!upgrade && !lockedQuestion && (
          <ChatInput value={draft} onChange={setDraft} onSend={send} busy={busy} label={inputLabel} />
        )}
      </div>
    </>
  )
}
