import { useFilePicker } from '../useFilePicker.js'
import './DropZone.css'
import { UploadIcon } from './icons.jsx'

export default function DropZone({ onFile }) {
  const { over, error, maxMb, open, dropProps, inputProps } = useFilePicker(onFile)

  function onKeyDown(e) {
    if (e.key !== 'Enter' && e.key !== ' ') return
    e.preventDefault()
    open()
  }

  return (
    <div className={over ? 'dropzone is-over' : 'dropzone'} role="button" tabIndex={0}
      onKeyDown={onKeyDown} {...dropProps}>
      <span className="dropzone-icon"><UploadIcon size={28} /></span>
      <strong>Drop a PDF here</strong>
      <span className="dropzone-hint">or <span className="dropzone-choose">choose a file</span> · up to {maxMb} MB</span>
      <p className="dropzone-error" role="alert">{error}</p>
      <input {...inputProps} />
    </div>
  )
}
