import './PdfToolbar.css'

export default function PdfToolbar({ page, total, onPage, zoom, minZoom, maxZoom, onZoom }) {
  return (
    <div className="pdf-toolbar mono">
      <div className="pdf-toolbar-group">
        <button type="button" aria-label="Previous page" disabled={page <= 1} onClick={() => onPage(page - 1)}>‹</button>
        <span>{page}{total ? ` / ${total}` : ''}</span>
        <button type="button" aria-label="Next page" disabled={!total || page >= total} onClick={() => onPage(page + 1)}>›</button>
      </div>
      <div className="pdf-toolbar-group">
        <button type="button" aria-label="Zoom out" disabled={zoom <= minZoom} onClick={() => onZoom(zoom - 0.25)}>−</button>
        <span>{Math.round(zoom * 100)}%</span>
        <button type="button" aria-label="Zoom in" disabled={zoom >= maxZoom} onClick={() => onZoom(zoom + 0.25)}>+</button>
        <button type="button" aria-label="Fit to width" disabled={zoom === 1} onClick={() => onZoom(1)}>Fit</button>
      </div>
    </div>
  )
}
