import { useEffect, useRef, useState } from 'react'

import './ConfirmDialog.css'

/** An in-page confirmation. `run` does the action; errors stay in the dialog. */
export default function ConfirmDialog({ title, children, confirm, run, onClose }) {
  const dialog = useRef(null)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  // showModal traps focus, closes on Escape and dims the page.
  useEffect(() => {
    const element = dialog.current
    element.showModal()
    return () => element.close()
  }, [])

  async function submit(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      await run()
      onClose()
    } catch (problem) {
      setError(problem.message)
      setBusy(false)
    }
  }

  return (
    <dialog className="dialog" ref={dialog} onCancel={(e) => { e.preventDefault(); onClose() }}>
      <form onSubmit={submit}>
        <h2>{title}</h2>
        {children}
        <p className="dialog-error" role="alert">{error}</p>
        <div className="dialog-actions">
          <button type="button" className="btn btn-quiet" onClick={onClose}>Cancel</button>
          <button type="submit" className="btn btn-primary" disabled={busy}>{confirm}</button>
        </div>
      </form>
    </dialog>
  )
}
