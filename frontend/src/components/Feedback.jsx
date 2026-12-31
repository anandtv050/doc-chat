import { useCallback, useRef, useState } from 'react'

import * as api from '../api.js'
import './Feedback.css'
import { ThumbDownIcon, ThumbUpIcon } from './icons.jsx'

const REASONS = [
  ['wrong_answer', 'Wrong answer'],
  ['not_in_document', 'Not in the document'],
  ['incomplete', 'Incomplete'],
  ['wrong_page', 'Wrong page'],
]

/** Thumbs under one answer. A click records the vote; after thumbs down, a reason is optional. */
export default function Feedback({ messageId, initial }) {
  const [rating, setRating] = useState(initial || null)
  const [open, setOpen] = useState(false)
  const [reason, setReason] = useState(null)
  const [comment, setComment] = useState('')
  const [note, setNote] = useState('')
  const queue = useRef(Promise.resolve()) // requests go one at a time, in the order clicked

  // Opened under the last answer, the form would sit below the visible part of the chat.
  const reveal = useCallback((form) => form?.scrollIntoView({ block: 'nearest' }), [])

  function save(next, extra) {
    const before = rating
    setRating(next)
    setNote('')
    queue.current = queue.current
      .then(() => (next ? api.setFeedback(messageId, { rating: next, ...extra }) : api.clearFeedback(messageId)))
      .then(() => { if (extra) setNote('Thanks for telling us.') })
      .catch(() => { setRating(before); setNote('Could not save that. Try again.') })
  }

  /** Clicking the selected thumb again removes the vote. */
  function vote(value) {
    const next = rating === value ? null : value
    setOpen(next === -1)
    setReason(null)
    setComment('')
    save(next)
  }

  function send(event) {
    event.preventDefault()
    setOpen(false)
    save(-1, { reason, comment })
  }

  return (
    <div className="feedback">
      <div className="feedback-thumbs">
        <button type="button" className="thumb" aria-label="Good answer" aria-pressed={rating === 1} onClick={() => vote(1)}>
          <ThumbUpIcon />
        </button>
        <button type="button" className="thumb" aria-label="Bad answer" aria-pressed={rating === -1} onClick={() => vote(-1)}>
          <ThumbDownIcon />
        </button>
        <span className="feedback-note" role="status">{note}</span>
      </div>
      {open && (
        <form className="feedback-form" ref={reveal} onSubmit={send}>
          <div className="reasons" role="group" aria-label="What was wrong?">
            {REASONS.map(([id, label]) => (
              <button type="button" className="reason" key={id} aria-pressed={reason === id}
                onClick={() => setReason(reason === id ? null : id)}>
                {label}
              </button>
            ))}
          </div>
          <p className="feedback-privacy">We may review answers you rate (thumbs up or down) to improve the product.</p>
          <div className="feedback-send">
            <input value={comment} onChange={(e) => setComment(e.target.value)} maxLength={500}
              placeholder="Add a comment (optional)" aria-label="Comment (optional)" />
            <button type="submit" className="btn">Send</button>
          </div>
        </form>
      )}
    </div>
  )
}
