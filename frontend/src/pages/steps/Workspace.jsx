import { lazy, Suspense, useState } from 'react'

import PageSkeleton from '../../components/PageSkeleton.jsx'
import PaywallCard from '../../components/PaywallCard.jsx'
import SplitDivider from '../../components/SplitDivider.jsx'
import { useSplit } from '../../useSplit.js'
import Chat from './Chat.jsx'
import Reading from './Reading.jsx'
import './Workspace.css'

// PDF.js is large: it is only downloaded once there is a document to show.
const PdfPane = lazy(() => import('../../components/PdfPane.jsx'))

/**
 * The reading, ready, answer and paywall steps: document on the left, conversation on
 * the right. The PDF pane stays mounted from step to step, so it never reloads.
 */
export default function Workspace({ step, doc, file, notice, onRetry, upgrade, onCloseUpgrade, ...chat }) {
  // Open where the latest answer pointed; `cited` pages carry the highlight bar.
  const [view, setView] = useState(() => {
    const cited = chat.messages.findLast((m) => m.role === 'assistant')?.pages || []
    return { page: cited[0] || 1, cited, jump: 0 }
  })
  const [chatShare, setChatShare] = useSplit()
  const showPage = (page, cited) => setView(({ jump }) => ({ page, cited, jump: jump + 1 }))

  return (
    <>
      <Suspense fallback={<section className="pdf-pane" aria-label="Document" data-clarity-mask="true"><div className="pdf-fallback"><PageSkeleton page={view.page} /></div></section>}>
        <PdfPane documentId={doc.id} file={file} page={view.page} jump={view.jump}
          cited={view.cited} total={doc.page_count} />
      </Suspense>
      <SplitDivider share={chatShare} onChange={setChatShare} />
      <section className="chat-pane" aria-label="Conversation" data-clarity-mask="true" style={{ '--chat-share': `${chatShare * 100}%` }}>
        <p className="notice" role="status">{notice}</p>
        {step === 'reading' ? (
          <>
            <Reading doc={doc} onRetry={onRetry} />
            {upgrade && <div className="chat-foot"><PaywallCard documents={upgrade === 'documents'} onClose={onCloseUpgrade} /></div>}
          </>
        ) : (
          <Chat doc={doc} onPage={showPage} upgrade={upgrade} onCloseUpgrade={onCloseUpgrade} {...chat} />
        )}
      </section>
    </>
  )
}
