import { useState } from 'react'

import './FeedbackList.css'
import { orDash, when } from './format.js'
import Loading from './Loading.jsx'
import Pager from './Pager.jsx'
import { useLoad } from './useLoad.js'

const REASONS = { wrong_answer: 'Wrong answer', not_in_document: 'Not in the document', incomplete: 'Incomplete', wrong_page: 'Wrong page', other: 'Other' }
const score = (value) => (value === null ? '—' : value.toFixed(3))

function Sources({ rows }) {
  if (!rows.length) return <p className="muted">No sources recorded.</p>
  return (
    <table className="table sources num">
      <thead><tr><th>Page</th><th>Rank</th><th>Vector</th><th>Keyword rank</th><th>RRF</th><th>Sent</th></tr></thead>
      <tbody>
        {rows.map((s) => (
          <tr key={s.rank} className={s.used_in_prompt ? undefined : 'muted'}>
            <td>p. {s.page}</td><td>{s.rank}</td><td>{score(s.vector_score)}</td><td>{orDash(s.keyword_rank)}</td>
            <td>{s.rrf_score.toFixed(4)}</td><td>{s.used_in_prompt ? 'sent' : 'not sent'}</td>
          </tr>
        ))}
      </tbody>
    </table>
  )
}

export default function FeedbackList() {
  const [filters, setFilters] = useState({ rating: '', reason: '', page: 1 })
  const { data, error } = useLoad('/feedback', filters)
  const set = (name) => (event) => setFilters({ ...filters, [name]: event.target.value, page: 1 })

  return (
    <>
      <h1>Rated answers</h1>
      <div className="toolbar">
        <select value={filters.rating} onChange={set('rating')} aria-label="Rating">
          <option value="">All ratings</option><option value="-1">Thumbs down</option><option value="1">Thumbs up</option>
        </select>
        <select value={filters.reason} onChange={set('reason')} aria-label="Reason">
          <option value="">Any reason</option>
          {Object.entries(REASONS).map(([id, label]) => <option key={id} value={id}>{label}</option>)}
        </select>
      </div>
      <p className="muted">Answer page not sent → retrieval. Sent but wrong → model.</p>
      {!data ? <Loading error={error} /> : (
        <>
          {data.rows.map((row) => (
            <article className="rated" key={row.id}>
              <p className="rated-meta">
                <strong>{row.rating === 1 ? 'Thumbs up' : 'Thumbs down'}</strong>
                {row.reason && ` · ${REASONS[row.reason]}`} · {when(row.rated_at)} · {row.file_name}
              </p>
              <dl>
                <dt>Question</dt><dd>{orDash(row.question)}</dd>
                <dt>Answer</dt><dd className="rated-answer">{row.answer}</dd>
                <dt>Comment</dt><dd>{orDash(row.comment)}</dd>
                <dt>Cited</dt><dd className="num">{row.pages.length ? row.pages.map((p) => `p. ${p}`).join(', ') : '—'}</dd>
                <dt>Top score</dt>
                <dd className="num">{score(row.top_score)}{row.llm_called === false && ' (below threshold: model not called)'}</dd>
              </dl>
              <Sources rows={row.sources} />
            </article>
          ))}
          {data.rows.length === 0 && <p className="muted">No rated answers match.</p>}
          <Pager page={filters.page} total={data.total} pageSize={data.page_size} onPage={(page) => setFilters({ ...filters, page })} />
        </>
      )}
    </>
  )
}
