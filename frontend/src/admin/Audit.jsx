import { useState } from 'react'
import { Link } from 'react-router-dom'

import { orDash, when } from './format.js'
import Loading from './Loading.jsx'
import Pager from './Pager.jsx'
import { useLoad } from './useLoad.js'

/** { plan: 'free', period_start: '…' } as "plan: free, period_start: …" */
const describe = (values = {}) => Object.entries(values).map(([key, value]) => `${key}: ${value}`).join(', ')

export default function Audit() {
  const [page, setPage] = useState(1)
  const { data, error } = useLoad('/audit', { page })

  return (
    <>
      <h1>Audit log</h1>
      {!data ? <Loading error={error} /> : data.rows.length === 0 ? <p className="muted">No admin actions yet.</p> : (
        <>
          <table className="table">
            <thead><tr><th>When</th><th>Admin</th><th>Action</th><th>User</th><th>Before</th><th>After</th></tr></thead>
            <tbody>
              {data.rows.map((l) => (
                <tr key={l.id}>
                  <td className="num">{when(l.created_at)}</td>
                  <td>{l.admin_email}</td>
                  <td className="num">{l.action}</td>
                  <td>{l.target_user_id ? <Link to={`/3eye/users/${l.target_user_id}`}>{l.target_email}</Link> : '—'}</td>
                  <td className="num">{orDash(describe(l.details.before))}</td>
                  <td className="num">{orDash(describe(l.details.after))}</td>
                </tr>
              ))}
            </tbody>
          </table>
          <Pager page={page} total={data.total} pageSize={data.page_size} onPage={setPage} />
        </>
      )}
    </>
  )
}
