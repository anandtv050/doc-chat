import { useState } from 'react'

import ChatInput from '../../components/ChatInput.jsx'
import ChatMessage from '../../components/ChatMessage.jsx'
import PaywallCard from '../../components/PaywallCard.jsx'
import PdfPane from '../../components/PdfPane.jsx'
import SuggestedQuestions from '../../components/SuggestedQuestions.jsx'

/** The ready, answer and paywall steps: conversation on the left, document on the right. */
export default function Chat({ doc, file, exchange, busy, inputLabel, onAsk, lockedQuestion, onNotNow }) {
  const [draft, setDraft] = useState('')
  const [view, setView] = useState({ page: exchange?.pages?.[0] || 1, jump: 0 })
  const showPage = (page) => setView(({ jump }) => ({ page, jump: jump + 1 }))

  async function send(question) {
    setDraft('')
    const result = await onAsk(question)
    if (!result) return setDraft(question) // not answered: keep what was typed
    if (result.pages.length) showPage(result.pages[0])
  }

  return (
    <div className="split">
      <section className="panel">
        <div className="pane-bar mono">{doc.file_name}</div>
        <div className="panel-body">
          {exchange ? (
            <ChatMessage {...exchange} onPage={showPage} />
          ) : (
            <>
              <h1>Ready. What would you like to know?</h1>
              <p className="hint">Pick one to start, or type your own below.</p>
              <SuggestedQuestions questions={doc.suggested_questions} onPick={send} disabled={busy} />
            </>
          )}
          <div className="panel-foot">
            {lockedQuestion
              ? <PaywallCard question={lockedQuestion} onClose={onNotNow} />
              : <ChatInput value={draft} onChange={setDraft} onSend={send} busy={busy} label={inputLabel} />}
          </div>
        </div>
      </section>
      <PdfPane documentId={doc.id} file={file} page={view.page} jump={view.jump} total={doc.page_count} />
    </div>
  )
}
