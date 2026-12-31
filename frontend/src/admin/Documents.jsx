import { useState } from 'react'
import { Link } from 'react-router-dom'

import { orDash, size, when } from './format.js'
import Loading from './Loading.jsx'
import Pager from './Pager.jsx'
import { useLoad } from './useLoad.js'

export default function Documents() {
  const [page, setPage] = useState(1)
  const { data, error } = useLoad('/documents', { page })

  return (
    <>
      <h1>Failed and stuck documents</h1>
      <p className="muted">Stuck means still processing after 10 minutes.</p>
      {!data ? <Loading error={error} /> : data.rows.length === 0 ? <p>Nothing failed or stuck.</p> : (
        <>
          <table className="table">
            <thead><tr><th>Document</th><th>User</th><th>Status</th><th>Error</th><th>Size</th><th>Uploaded</th></tr></thead>
            <tbody>
              {data.rows.map((d) => (
                <tr key={d.id}>
                  <td>{d.file_name}</td>
                  <td><Link to={`/3eye/users/${d.user_id}`}>{d.email}</Link></td>
                  <td>{d.status}</td>
                  <td>{orDash(d.error)}</td>
                  <td className="num">{size(d.size_bytes)}</td>
                  <td className="num">{when(d.created_at)}</td>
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
