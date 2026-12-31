import './ProgressBar.css'

export default function ProgressBar({ value = 0, max = 0 }) {
  const percent = max ? Math.round((value / max) * 100) : 0
  return (
    <div className="progress" role="progressbar" aria-label="Reading progress"
      aria-valuenow={percent} aria-valuemin={0} aria-valuemax={100}>
      <div className="progress-fill" style={{ width: `${percent}%` }} />
    </div>
  )
}
