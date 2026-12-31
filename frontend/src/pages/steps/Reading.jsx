import ProgressBar from '../../components/ProgressBar.jsx'
import { isPreparing } from './isPreparing.js'
import './Reading.css'

export default function Reading({ doc, onRetry }) {
  const failed = doc.status === 'failed'
  const preparing = isPreparing(doc)
  return (
    <div className="chat-scroll">
      {failed ? (
        <div role="alert">
          <h1>We couldn't read this file.</h1>
          <p>{doc.error || 'It may be damaged, password protected, or made only of scanned images.'}</p>
          <button type="button" className="btn btn-primary" onClick={onRetry}>Try another file</button>
        </div>
      ) : preparing ? (
        <p className="preparing" role="status">
          Preparing a few questions
          <span className="dots" aria-hidden="true"><span>.</span><span>.</span><span>.</span></span>
        </p>
      ) : (
        <>
          <h1>Reading your document…</h1>
          <ProgressBar value={doc.pages_done} max={doc.page_count} />
          <p className="mono progress-text">
            {doc.page_count ? `Page ${doc.pages_done} of ${doc.page_count}` : 'Opening your file'} · usually under a minute
          </p>
        </>
      )}
    </div>
  )
}
