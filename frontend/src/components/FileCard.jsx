import './FileCard.css'
import { PdfIcon } from './icons.jsx'

function sizeText(bytes) {
  if (bytes < 1024 * 1024) return `${Math.max(1, Math.round(bytes / 1024))} KB`
  return `${(bytes / 1024 / 1024).toFixed(1)} MB`
}

export default function FileCard({ file, onChange }) {
  return (
    <div className="file-card">
      <span className="file-card-icon"><PdfIcon /></span>
      <div className="file-card-text">
        <p className="mono file-card-name">{file.name}</p>
        <p className="file-card-meta">{sizeText(file.size)} · ready to read</p>
      </div>
      <button type="button" className="link" onClick={onChange}>Change</button>
    </div>
  )
}
