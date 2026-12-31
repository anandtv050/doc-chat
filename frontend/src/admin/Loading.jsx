/** Shown in place of a page's content until its data arrives. */
export default function Loading({ error }) {
  return <p className="muted" role="status">{error || 'Loading…'}</p>
}
