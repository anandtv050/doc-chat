import './UsageRow.css'

/** "Questions  1 of 1 used" over a thin bar. No limit: just the count. */
export default function UsageRow({ label, used, limit }) {
  const limited = limit !== null && limit !== undefined
  const full = limited && used >= limit
  return (
    <div className={full ? 'usage-row is-full' : 'usage-row'}>
      <div className="usage-text">
        <span>{label}</span>
        <span>{limited ? `${Math.min(used, limit)} of ${limit} used` : `${used} used · unlimited`}</span>
      </div>
      {limited && (
        <div className="usage-track" role="progressbar" aria-label={label} aria-valuemin={0} aria-valuemax={limit} aria-valuenow={Math.min(used, limit)}>
          <div className="usage-fill" style={{ width: `${Math.min(100, (used / limit) * 100)}%` }} />
        </div>
      )}
    </div>
  )
}
