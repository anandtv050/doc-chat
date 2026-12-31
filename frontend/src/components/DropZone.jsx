import { useState } from 'react'

import './DropZone.css'
import { UploadIcon } from './icons.jsx'

const MAX_MB = 25

function problemWith(file) {
  if (!file.name.toLowerCase().endsWith('.pdf')) return 'That file is not a PDF. Please choose a .pdf file.'
  if (file.size === 0) return 'That file is empty. Please choose another PDF.'
  if (file.size > MAX_MB * 1024 * 1024) return `That PDF is larger than ${MAX_MB} MB. Please choose a smaller one.`
  return null
}

export default function DropZone({ onFile }) {
  const [over, setOver] = useState(false)
  const [error, setError] = useState('')

  function take(file) {
    if (!file) return
    const problem = problemWith(file)
    setError(problem || '')
    if (!problem) onFile(file)
  }

  return (
    <>
      <label
        className={over ? 'dropzone is-over' : 'dropzone'}
        onDragOver={(e) => { e.preventDefault(); setOver(true) }}
        onDragLeave={() => setOver(false)}
        onDrop={(e) => { e.preventDefault(); setOver(false); take(e.dataTransfer.files[0]) }}
      >
        <UploadIcon />
        <strong>Drop a PDF here</strong>
        <span>or choose a file · up to {MAX_MB} MB</span>
        <input
          type="file"
          className="sr-only"
          accept="application/pdf,.pdf"
          onChange={(e) => { take(e.target.files[0]); e.target.value = '' }}
        />
      </label>
      <p className="dropzone-error" role="alert">{error}</p>
    </>
  )
}
