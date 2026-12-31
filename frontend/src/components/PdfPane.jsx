import { useEffect, useState } from 'react'

import { getDocumentFile } from '../api.js'
import './PdfPane.css'

/**
 * Shows the PDF. An iframe cannot send the Authorization header, so the file is
 * fetched first and shown from a blob: URL. `file` skips the fetch after an upload.
 */
export default function PdfPane({ documentId, file, page = 1, total, jump = 0 }) {
  const source = file || documentId
  const [loaded, setLoaded] = useState({}) // { source, url } or { source, failed }
  const current = loaded.source === source ? loaded : {}

  useEffect(() => {
    let url = ''
    let stale = false
    Promise.resolve(file || getDocumentFile(documentId))
      .then((blob) => {
        if (stale) return
        url = URL.createObjectURL(new Blob([blob], { type: 'application/pdf' }))
        setLoaded({ source: file || documentId, url })
      })
      .catch(() => !stale && setLoaded({ source: file || documentId, failed: true }))
    return () => {
      stale = true
      if (url) URL.revokeObjectURL(url)
    }
  }, [documentId, file])

  return (
    <section className="pdf-pane" aria-label="Document">
      <div className="pane-bar mono">Page {page}{total ? ` / ${total}` : ''}</div>
      {current.url
        // The key reloads the viewer: changing only #page does not move an open PDF.
        ? <iframe key={`${page}-${jump}`} src={`${current.url}#page=${page}`} title="Your PDF" />
        : <p className="pdf-pane-note">{current.failed ? 'The preview could not be loaded.' : 'Loading preview…'}</p>}
    </section>
  )
}
