import './SplitDivider.css'

const MIN_CHAT = 420 // matches Workspace.css
const MIN_PDF = 360
const STEP = 24

/** The draggable line between the PDF and the chat. Left/right arrows move it too. */
export default function SplitDivider({ share, onChange }) {
  function resize(handle, chatWidth) {
    const total = handle.parentElement.clientWidth
    onChange(Math.max(MIN_CHAT, Math.min(chatWidth, total - MIN_PDF)) / total)
  }

  function onPointerMove(e) {
    const handle = e.currentTarget
    if (!handle.hasPointerCapture(e.pointerId)) return
    resize(handle, handle.parentElement.getBoundingClientRect().right - e.clientX)
  }

  function onKeyDown(e) {
    const move = { ArrowLeft: STEP, ArrowRight: -STEP }[e.key] // the chat is on the right
    if (!move) return
    e.preventDefault()
    resize(e.currentTarget, e.currentTarget.nextElementSibling.offsetWidth + move)
  }

  return (
    <div className="split-divider" role="separator" tabIndex={0} aria-orientation="vertical"
      aria-label="Resize chat and document" aria-valuenow={Math.round(share * 100)} aria-valuemin={0} aria-valuemax={100}
      onPointerDown={(e) => { e.preventDefault(); e.currentTarget.setPointerCapture(e.pointerId); e.currentTarget.focus() }}
      onPointerMove={onPointerMove} onKeyDown={onKeyDown} />
  )
}
