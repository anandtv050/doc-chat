import { useState } from 'react'
import { Link } from 'react-router-dom'

import { day, orDash, usd, when } from './format.js'
import Loading from './Loading.jsx'
import Pager from './Pager.jsx'
import { useLoad } from './useLoad.js'

export default function Users() {
  const [filters, setFilters] = useState({ q: '', plan: '', status: '', sort: 'joined', page: 1 })
  const { data, error } = useLoad('/users', filters)
  // Any change to the filters starts again at page 1.
  const set = (name) => (event) => setFilters({ ...filters, [name]: event.target.value, page: 1 })

  return (
    <>
      <h1>Users</h1>
      <div className="toolbar">
        <input type="search" value={filters.q} onChange={set('q')} placeholder="Email or name" aria-label="Search by email or name" />
        <select value={filters.plan} onChange={set('plan')} aria-label="Plan">
          <option value="">All plans</option><option value="free">Free</option><option value="plus">Plus</option><option value="pro">Pro</option>
        </select>
        <select value={filters.status} onChange={set('status')} aria-label="Status">
          <option value="">Any status</option><option value="active">Active</option><option value="blocked">Blocked</option>
        </select>
        <select value={filters.sort} onChange={set('sort')} aria-label="Sort by">
          <option value="joined">Newest first</option><option value="last_seen">Last seen</option><option value="cost">Highest cost</option>
        </select>
      </div>
      {!data ? <Loading error={error} /> : (
        <>
          <table className="table">
            <thead>
              <tr><th>Email</th><th>Name</th><th>Plan</th><th>Status</th><th>Questions</th><th>Documents</th><th>Cost (period)</th><th>Last seen</th><th>Joined</th></tr>
            </thead>
            <tbody>
              {data.rows.map((u) => (
                <tr key={u.id}>
                  <td><Link to={`/3eye/users/${u.id}`}>{u.email}</Link></td>
                  <td>{orDash(u.name)}</td>
                  <td>{u.plan}</td>
                  <td>{u.status}</td>
                  <td className="num">{u.questions_used} / {u.question_limit ?? '∞'}</td>
                  <td className="num">{u.documents}</td>
                  <td className="num">{usd(u.cost_usd)}</td>
                  <td className="num">{when(u.last_seen_at)}</td>
                  <td className="num">{day(u.joined)}</td>
                </tr>
              ))}
            </tbody>
          </table>
          {data.rows.length === 0 && <p className="muted">No users match.</p>}
          <Pager page={filters.page} total={data.total} pageSize={data.page_size} onPage={(page) => setFilters({ ...filters, page })} />
        </>
      )}
    </>
  )
}
