import { useEffect } from 'react'
import { Route, Routes, useLocation } from 'react-router-dom'

import AdminGate from './pages/AdminGate.jsx'
import ChatPdf from './pages/ChatPdf.jsx'
import Home from './pages/Home.jsx'
import HowItWorks from './pages/HowItWorks.jsx'
import NotFound from './pages/NotFound.jsx'
import Suspended from './pages/Suspended.jsx'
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
  const { session, suspended } = useMe()
  if (suspended) return <Suspended />
  return (
    <Routes key={session}>
      <Route path="/" element={<Home />} />
      <Route path="/pdf" element={<ChatPdf />} />
      <Route path="/how-it-works" element={<HowItWorks />} />
      <Route path="/3eye/*" element={<AdminGate />} />
      <Route path="*" element={<NotFound />} />
    </Routes>
  )
}
