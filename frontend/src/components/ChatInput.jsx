import './ChatInput.css'
import { SendIcon } from './icons.jsx'

export default function ChatInput({ value, onChange, onSend, label, busy }) {
  function submit(event) {
    event.preventDefault()
    if (value.trim() && !busy) onSend(value.trim())
  }
  return (
    <form className="chat-input" onSubmit={submit}>
      <label htmlFor="question" className="mono">{label}</label>
      <div className="chat-input-row">
        <input id="question" type="text" value={value} maxLength={500} autoComplete="off"
          placeholder="Ask about this document" onChange={(e) => onChange(e.target.value)} />
        <button type="submit" className="btn btn-primary" aria-label="Send question" disabled={busy}>
          <SendIcon />
        </button>
      </div>
    </form>
  )
}
