import PdfPane from '../../components/PdfPane.jsx'
import ProgressBar from '../../components/ProgressBar.jsx'

export default function Reading({ doc, file, onRetry }) {
  const failed = doc.status === 'failed'
  return (
    <div className="split">
      <section className="panel">
        <div className="pane-bar mono">{doc.file_name} · {failed ? 'not read' : 'reading…'}</div>
        <div className="panel-body">
          {failed ? (
            <div role="alert">
              <h1>We couldn't read this file.</h1>
              <p>It may be damaged, password protected, or made only of scanned images.</p>
              <button type="button" className="btn btn-primary" onClick={onRetry}>Try another file</button>
            </div>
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
      </section>
      <PdfPane documentId={doc.id} file={file} total={doc.page_count} />
    </div>
  )
}
