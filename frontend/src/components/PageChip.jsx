import './PageChip.css'

export default function PageChip({ page, onClick }) {
  return (
    <button type="button" className="page-chip mono" onClick={() => onClick(page)} aria-label={`Show page ${page}`}>
      <span>p. {page}</span>
    </button>
  )
}
