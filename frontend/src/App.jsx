import { useEffect } from 'react'
import { Navigate, Route, Routes, useLocation } from 'react-router-dom'

import ChatPdf from './pages/ChatPdf.jsx'
import Home from './pages/Home.jsx'
import HowItWorks from './pages/HowItWorks.jsx'
import { useMe } from './useMe.js'

/** Start each page at the top, or at the #section in the link. */
function useScrollToHash() {
  const { pathname, hash } = useLocation()
  useEffect(() => {
    const target = hash && document.getElementById(hash.slice(1))
    if (target) target.scrollIntoView()
    else window.scrollTo(0, 0)
  }, [pathname, hash])
}

export default function App() {
  useScrollToHash()
  const { session } = useMe()
  return (
    <Routes key={session}>
      <Route path="/" element={<Home />} />
      <Route path="/pdf" element={<ChatPdf />} />
      <Route path="/how-it-works" element={<HowItWorks />} />
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  )
}
