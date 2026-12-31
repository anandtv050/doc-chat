import './FileName.css'

const TAIL = 12 // characters kept at the end, so ".pdf" and what precedes it stay visible

/** A long name is cut in the middle; the full name is in the tooltip. */
export default function FileName({ name, pages }) {
  const split = name.length > TAIL * 2 ? name.length - TAIL : name.length
  return (
    <div className="file-name mono" title={name}>
      <span className="file-name-head">{name.slice(0, split)}</span>
      <span className="file-name-tail">{name.slice(split)}</span>
      {pages > 0 && <span className="file-name-pages"> · {pages} pages</span>}
    </div>
  )
}
