import { useState } from 'react'

import { day, usd } from './format.js'
import Loading from './Loading.jsx'
import './Overview.css'
import { useLoad } from './useLoad.js'

const RANGES = [[1, 'Today'], [7, 'Last 7 days'], [30, 'Last 30 days']]

function cards(c) {
  const share = c.signups ? `${Math.round((c.paid_signups / c.signups) * 100)}%` : '—'
  return [
    ['Signups', c.signups],
    ['Active users', c.active_users],
    ['Questions', c.questions],
    ['Uploads', c.uploads],
    ['Failed uploads', c.failed_uploads],
    ['LLM cost', usd(c.cost_usd)],
    ['Avg cost per question', usd(c.cost_per_question, 5)],
    ['Free → paid', share, `${c.paid_signups} of ${c.signups} new users are on a paid plan`],
    ['Thumbs up / down', `${c.thumbs_up} / ${c.thumbs_down}`],
  ]
}

function Bars({ title, rows, value, text }) {
  const max = Math.max(...rows.map(value), 0)
  return (
    <section>
      <h2>{title}</h2>
      <ul className="bars">
        {rows.map((row) => (
          <li key={row.day}>
            <span className="num">{day(row.day)}</span>
            <span className="bar"><span style={{ width: `${max ? (value(row) / max) * 100 : 0}%` }} /></span>
            <span className="num">{text(row)}</span>
          </li>
        ))}
      </ul>
    </section>
  )
}

export default function Overview() {
  const [days, setDays] = useState(7)
  const { data, error } = useLoad('/overview', { days })

  return (
    <>
      <h1>Overview</h1>
      <div className="toolbar" role="group" aria-label="Period">
        {RANGES.map(([value, label]) => (
          <button type="button" className="btn" key={value} aria-pressed={days === value} onClick={() => setDays(value)}>{label}</button>
        ))}
      </div>
      {!data ? <Loading error={error} /> : (
        <>
          <dl className="stats">
            {cards(data.cards).map(([label, value, hint]) => (
              <div key={label} title={hint}>
                <dt>{label}</dt>
                <dd className="mono">{value}</dd>
              </div>
            ))}
          </dl>
          <Bars title="Questions per day (UTC)" rows={data.daily} value={(r) => r.questions} text={(r) => r.questions} />
          <Bars title="Cost per day (UTC)" rows={data.daily} value={(r) => Number(r.cost_usd)} text={(r) => usd(r.cost_usd)} />
        </>
      )}
    </>
  )
}
