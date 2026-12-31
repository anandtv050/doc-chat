import { Link, useParams } from 'react-router-dom'

import UsageRow from '../components/UsageRow.jsx'
import { day, orDash, size, usd, when } from './format.js'
import Loading from './Loading.jsx'
import UserActions from './UserActions.jsx'
import './UserDetail.css'
import { useLoad } from './useLoad.js'

export default function UserDetail() {
  const { id } = useParams()
  const { data, error, reload } = useLoad(`/users/${id}`)
  if (!data) return <><h1>User</h1><Loading error={error} /></>
  const { user, plan, limits, used, documents, events } = data

  return (
    <>
      <p><Link to="/3eye/users" className="link">← Users</Link></p>
      <h1 className="detail-title">{user.email} <span className="plan-badge mono">{plan.name}</span></h1>
      <p className="muted">
        {orDash(user.name)} · {user.status}{user.role === 'admin' && ' · admin'} · joined {day(user.joined)} · last seen {when(user.last_seen_at)}
      </p>
      <UserActions user={user} plan={plan} onDone={reload} />

      <h2>Usage</h2>
      <div className="detail-usage">
        <UsageRow label="Questions" used={used.questions} limit={limits.questions} />
        <UsageRow label="Documents" used={used.documents} limit={limits.documents} />
        <p className="muted">Period since {data.period_start} · cost <span className="num">{usd(data.period_cost_usd)}</span></p>
        <p>Lifetime cost <span className="num">{usd(data.lifetime_cost_usd)}</span></p>
      </div>

      <h2>Documents</h2>
      {documents.length === 0 ? <p className="muted">None.</p> : (
        <table className="table">
          <thead><tr><th>Name</th><th>Pages</th><th>Size</th><th>Status</th><th>Error</th><th>Created</th><th>Deleted</th></tr></thead>
          <tbody>
            {documents.map((d) => (
              <tr key={d.id}>
                <td>{d.file_name}</td><td className="num">{orDash(d.page_count)}</td><td className="num">{size(d.size_bytes)}</td>
                <td>{d.status}</td><td>{orDash(d.error)}</td>
                <td className="num">{when(d.created_at)}</td><td className="num">{when(d.deleted_at)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}

      <h2>Recent model calls and events (last 50)</h2>
      {events.length === 0 ? <p className="muted">None.</p> : (
        <table className="table">
          <thead><tr><th>Time</th><th>Kind</th><th>Model</th><th>Tokens in / out</th><th>Cost</th><th>Latency</th><th>Error</th></tr></thead>
          <tbody>
            {events.map((e) => (
              <tr key={e.id}>
                <td className="num">{when(e.created_at)}</td><td>{e.kind}</td><td>{orDash(e.model)}</td>
                <td className="num">{e.tokens_in} / {e.tokens_out}</td><td className="num">{usd(e.cost_usd, 6)}</td>
                <td className="num">{e.latency_ms === null ? '—' : `${e.latency_ms} ms`}</td><td>{orDash(e.error)}</td>
              </tr>
            ))}
          </tbody>
        </table>
      )}
    </>
  )
}
