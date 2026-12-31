import './PageChip.css'

/** Sits at the end of the answer's text. */
export default function PageChip({ page, onClick }) {
  return (
    <button type="button" className="page-chip mono" onClick={() => onClick(page)} aria-label={`Show page ${page}`}>
      p. {page}
    </button>
  )
}
