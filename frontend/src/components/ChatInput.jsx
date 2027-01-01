import './ChatInput.css'
import { SendIcon } from './icons.jsx'

/** `hint` is the line above the box (what is left on the plan). */
export default function ChatInput({ value, onChange, onSend, hint, busy }) {
  function submit(event) {
    event.preventDefault()
    if (value.trim() && !busy) onSend(value.trim())
  }
  return (
    <form className="chat-input" onSubmit={submit} data-clarity-mask="true">
      {hint && <div id="question-hint">{hint}</div>}
      <div className="chat-input-row">
        <input type="text" id="question" value={value} autoComplete="off"
          aria-label="Your question" aria-describedby={hint ? 'question-hint' : undefined}
          placeholder="Ask about this document" onChange={(e) => onChange(e.target.value)} />
        <button type="submit" className="btn btn-primary" aria-label="Send question" disabled={busy}>
          <SendIcon />
        </button>
      </div>
    </form>
  )
}
