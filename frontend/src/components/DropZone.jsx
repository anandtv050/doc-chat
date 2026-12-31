import { useFilePicker } from '../useFilePicker.js'
import './DropZone.css'
import { UploadIcon } from './icons.jsx'

export default function DropZone({ onFile }) {
  const { over, error, open, dropProps, inputProps } = useFilePicker(onFile)

  function onKeyDown(e) {
    if (e.key !== 'Enter' && e.key !== ' ') return
    e.preventDefault()
    open()
  }

  return (
    <div className={over ? 'dropzone is-over' : 'dropzone'} role="button" tabIndex={0}
      onKeyDown={onKeyDown} {...dropProps}>
      <UploadIcon />
      <strong>Drop a PDF here</strong>
      <span>or choose a file · up to 25 MB</span>
      <p className="dropzone-error" role="alert">{error}</p>
      <input {...inputProps} />
    </div>
  )
}
