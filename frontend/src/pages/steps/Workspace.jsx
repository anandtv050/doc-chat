import { lazy, Suspense, useState } from 'react'

import Chat from './Chat.jsx'
import { isPreparing } from './isPreparing.js'
import Reading from './Reading.jsx'
import './Workspace.css'

// PDF.js is large: it is only downloaded once there is a document to show.
const PdfPane = lazy(() => import('../../components/PdfPane.jsx'))

/**
 * The reading, ready, answer and paywall steps: conversation on the left, document on
 * the right. The PDF pane stays mounted from step to step, so it never reloads.
 */
export default function Workspace({ step, doc, file, notice, onRetry, ...chat }) {
  const [view, setView] = useState({ page: chat.exchange?.pages?.[0] || 1, jump: 0 })
  const showPage = (page) => setView(({ jump }) => ({ page, jump: jump + 1 }))

  return (
    <>
      <section className="chat-pane" aria-label="Conversation">
        <div className="pane-bar mono">
          {doc.file_name}
          {step === 'reading' && !isPreparing(doc) && (doc.status === 'failed' ? ' · not read' : ' · reading…')}
        </div>
        <p className="notice" role="status">{notice}</p>
        {step === 'reading'
          ? <Reading doc={doc} onRetry={onRetry} />
          : <Chat doc={doc} onPage={showPage} {...chat} />}
      </section>
      <Suspense fallback={<section className="pdf-pane" aria-label="Document" />}>
        <PdfPane documentId={doc.id} file={file} page={view.page} jump={view.jump}
          cited={chat.exchange?.pages} total={doc.page_count} />
      </Suspense>
    </>
  )
}
