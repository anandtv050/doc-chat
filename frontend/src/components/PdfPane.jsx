import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { Document, pdfjs } from 'react-pdf'
import workerUrl from 'pdfjs-dist/legacy/build/pdf.worker.min.mjs?url'

import { getDocumentFile } from '../api.js'
import PageSkeleton from './PageSkeleton.jsx'
import './PdfPane.css'
import PdfSheet from './PdfSheet.jsx'
import PdfToolbar from './PdfToolbar.jsx'

pdfjs.GlobalWorkerOptions.workerSrc = workerUrl

const OPTIONS = {
  cMapUrl: '/assets/pdfjs/cmaps/',
  standardFontDataUrl: '/assets/pdfjs/standard_fonts/',
  wasmUrl: '/assets/pdfjs/wasm/',
}
const GAP = 16 // around and between pages; matches PdfPane.css
const BORDER = 1 // of each page, on every side
const MIN_ZOOM = 0.5
const MAX_ZOOM = 2

function scrollToPage(box, page) {
  const target = box.querySelector(`[data-page="${page}"]`)
  if (!target) return
  const still = window.matchMedia('(prefers-reduced-motion: reduce)').matches
  box.scrollTo({ top: target.offsetTop - GAP, behavior: still ? 'auto' : 'smooth' })
}

/** The PDF itself. `file` is used right after an upload; otherwise it is fetched with the token. */
export default function PdfPane({ documentId, file, page = 1, jump = 0, cited = [], total }) {
  const source = file || documentId
  const [loaded, setLoaded] = useState({}) // { source, blob } or { source, failed }
  const current = loaded.source === source ? loaded : {}

  useEffect(() => {
    let stale = false
    const key = file || documentId
    Promise.resolve(file || getDocumentFile(documentId))
      .then((blob) => !stale && setLoaded({ source: key, blob }))
      .catch(() => !stale && setLoaded({ source: key, failed: true }))
    return () => { stale = true }
  }, [documentId, file])

  const [shapes, setShapes] = useState(null) // { blob, ratios: height / width of every page }
  const ratios = shapes && shapes.blob === current.blob ? shapes.ratios : null
  const [fitWidth, setFitWidth] = useState(0)
  const [zoom, setZoom] = useState(1)
  const [near, setNear] = useState(() => new Set()) // pages worth drawing
  const [visiblePage, setVisiblePage] = useState(1)
  const scroller = useRef(null)
  const position = useRef(0) // how far down we are, 0 to 1
  const pageWidth = Math.max(0, Math.floor(fitWidth * zoom) - 2 * BORDER) // the drawing itself
  const ready = Boolean(ratios && pageWidth > 0)

  // Every page gets its true height up front, so scrolling to page N lands on page N.
  async function measure(pdf) {
    const blob = current.blob
    const sizes = await Promise.all(Array.from({ length: pdf.numPages }, async (_, i) => {
      const { width, height } = (await pdf.getPage(i + 1)).getViewport({ scale: 1 })
      return height / width
    })).catch(() => null) // the document was closed meanwhile
    if (sizes) setShapes({ blob, ratios: sizes })
  }

  useEffect(() => {
    let timer
    let first = true
    const observer = new ResizeObserver(([entry]) => {
      clearTimeout(timer)
      timer = setTimeout(() => setFitWidth(entry.contentRect.width), first ? 0 : 120)
      first = false
    })
    observer.observe(scroller.current)
    return () => { observer.disconnect(); clearTimeout(timer) }
  }, [])

  // Draw only pages on or near the screen: a long PDF would otherwise use too much memory.
  useEffect(() => {
    if (!ready) return undefined
    const observer = new IntersectionObserver((entries) => setNear((old) => {
      const next = new Set(old)
      entries.forEach((e) => next[e.isIntersecting ? 'add' : 'delete'](Number(e.target.dataset.page)))
      return next
    }), { root: scroller.current, rootMargin: '100% 0px' })
    scroller.current.querySelectorAll('[data-page]').forEach((el) => observer.observe(el))
    return () => observer.disconnect()
  }, [ready, ratios])

  // Keep the same place in the document when the zoom or the pane width changes.
  useLayoutEffect(() => {
    const box = scroller.current
    box.scrollTop = position.current * box.scrollHeight
  }, [pageWidth])

  // Jump to a cited page (also when the same chip is clicked again).
  useEffect(() => {
    if (ready) scrollToPage(scroller.current, page)
  }, [ready, page, jump])

  function onScroll() {
    const box = scroller.current
    position.current = box.scrollTop / box.scrollHeight
    // The page a third of the way down the pane is the one being read.
    const line = box.scrollTop + box.clientHeight / 3
    let now = 1
    for (const el of box.querySelectorAll('[data-page]')) {
      if (el.offsetTop > line) break
      now = Number(el.dataset.page)
    }
    // A short last page may never reach that line: at the very end it is the current one.
    if (box.scrollTop > 0 && box.scrollTop + box.clientHeight >= box.scrollHeight - 2) now = ratios?.length || now
    setVisiblePage(now)
  }

  const failure = <p className="pdf-pane-note">The preview could not be loaded.</p>

  return (
    <section className="pdf-pane" aria-label="Document" data-clarity-mask="true">
      <PdfToolbar page={visiblePage} total={ratios?.length || total}
        onPage={(n) => scrollToPage(scroller.current, n)}
        zoom={zoom} minZoom={MIN_ZOOM} maxZoom={MAX_ZOOM} onZoom={setZoom} />
      <div className="pdf-scroll" ref={scroller} onScroll={onScroll} tabIndex={0}>
        {current.failed && failure}
        {!current.failed && !ratios && ( // fetching, opening or measuring the document
          <div className="pdf-page pdf-first"><PageSkeleton page={page} /></div>
        )}
        {current.blob && !current.failed && (
          <Document file={current.blob} options={OPTIONS} suspense={false}
            onLoadSuccess={measure} onLoadError={() => setLoaded({ source, failed: true })} loading={null}>
            {ratios?.map((ratio, i) => (
              <div key={i + 1} data-page={i + 1} className={cited.includes(i + 1) ? 'pdf-page is-cited' : 'pdf-page'}
                style={{ width: pageWidth + 2 * BORDER, height: Math.floor(pageWidth * ratio) + 2 * BORDER }}>
                {near.has(i + 1)
                  ? <PdfSheet number={i + 1} width={pageWidth} />
                  : <PageSkeleton page={i + 1} />}
              </div>
            ))}
          </Document>
        )}
      </div>
    </section>
  )
}
