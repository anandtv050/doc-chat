import './PdfToolbar.css'

export default function PdfToolbar({ page, total, zoom, minZoom, maxZoom, onZoom }) {
  return (
    <div className="pdf-toolbar mono">
      <span>Page {page}{total ? ` / ${total}` : ''}</span>
      <div className="pdf-toolbar-zoom">
        <button type="button" aria-label="Zoom out" disabled={zoom <= minZoom} onClick={() => onZoom(zoom - 0.25)}>−</button>
        <span>{Math.round(zoom * 100)}%</span>
        <button type="button" aria-label="Zoom in" disabled={zoom >= maxZoom} onClick={() => onZoom(zoom + 0.25)}>+</button>
        <button type="button" aria-label="Fit width" disabled={zoom === 1} onClick={() => onZoom(1)}>fit width</button>
      </div>
    </div>
  )
}
