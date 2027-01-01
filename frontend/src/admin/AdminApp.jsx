import { NavLink, Route, Routes } from 'react-router-dom'

import Wordmark from '../components/Wordmark.jsx'
import NotFound from '../pages/NotFound.jsx'
import './admin.css'
import Audit from './Audit.jsx'
import Documents from './Documents.jsx'
import FeedbackList from './FeedbackList.jsx'
import UserDetail from './UserDetail.jsx'
import Users from './Users.jsx'
import Overview from './Overview.jsx'

const PAGES = [
  { path: '', label: 'Overview', element: <Overview /> },
  { path: '/users', label: 'Users', element: <Users /> },
  { path: '/feedback', label: 'Feedback', element: <FeedbackList /> },
  { path: '/documents', label: 'Documents', element: <Documents /> },
  { path: '/audit', label: 'Audit', element: <Audit /> },
]

export default function AdminApp() {
  return (
    <>
      <p className="admin-small">Open on a larger screen</p>
      <div className="admin" data-clarity-mask="true">
        <aside className="admin-side">
          <div className="admin-brand"><Wordmark /><span className="mono">3eye</span></div>
          <nav aria-label="Admin">
            {PAGES.map(({ path, label }) => (
              <NavLink key={label} to={`/3eye${path}`} end={path === ''}>{label}</NavLink>
            ))}
          </nav>
        </aside>
        <main className="admin-main">
          <Routes>
            {PAGES.map(({ path, element, detail }) => (
              <Route key={path} path={detail || path || '/'} element={element} />
            ))}
            <Route path="/users/:id" element={<UserDetail />} />
            <Route path="*" element={<NotFound />} />
          </Routes>
        </main>
      </div>
    </>
  )
}
