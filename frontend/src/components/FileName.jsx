import { clarityId } from '../analytics.js'
import './FileName.css'

const HEAD = 20
const TAIL = 12 // characters kept at the end, so ".pdf" and what precedes it stay visible

/**
 * A long name is cut in the middle (and further by CSS if the space is narrower);
 * the full name is in the tooltip,
 * except where Clarity runs: its masking cannot be relied on to cover attributes.
 */
export default function FileName({ name, pages }) {
  const short = name.length > HEAD + TAIL + 1 ? `${name.slice(0, HEAD)}…${name.slice(-TAIL)}` : name
  const split = short.length > TAIL * 2 ? short.length - TAIL : short.length
  return (
    <div className="file-name mono" title={clarityId() ? undefined : name} data-clarity-mask="true">
      <span className="file-name-head">{short.slice(0, split)}</span>
      <span className="file-name-tail">{short.slice(split)}</span>
      {pages > 0 && <span className="file-name-pages"> · {pages} pages</span>}
    </div>
  )
}
