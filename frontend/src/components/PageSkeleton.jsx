import './PageSkeleton.css'

/** Stands in for a page that is not drawn yet. */
export default function PageSkeleton({ page }) {
  return (
    <div className="page-skeleton">
      {[1, 2, 3, 4, 5, 6].map((line) => <span key={line} className="skeleton-line" aria-hidden="true" />)}
      <p className="mono">Loading page {page}…</p>
    </div>
  )
}
