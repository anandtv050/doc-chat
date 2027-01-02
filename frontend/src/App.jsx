import { useEffect } from 'react'
import { Route, Routes, useLocation } from 'react-router-dom'

import { LANDINGS, PAGES } from './content/pages.js'
import { startClarity } from './analytics.js'
import AdminGate from './pages/AdminGate.jsx'
import ChatPdf from './pages/ChatPdf.jsx'
import Home from './pages/Home.jsx'
import HowItWorks from './pages/HowItWorks.jsx'
import LandingPage from './pages/LandingPage.jsx'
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

/** The tab title after moving between pages. Search engines get it in the prerendered HTML. */
function usePageTitle() {
  const { pathname } = useLocation()
  useEffect(() => {
    document.title = PAGES.find((page) => page.path === pathname)?.title || 'docchat'
  }, [pathname])
}

/** Not on /3eye. The server decides which other pages may load it. */
function useClarity() {
  const { pathname } = useLocation()
  useEffect(() => {
    if (!pathname.startsWith('/3eye')) startClarity()
  }, [pathname])
}

export default function App() {
  useScrollToHash()
  usePageTitle()
  useClarity()
  const { session, suspended } = useMe()
  if (suspended) return <Suspended />
  return (
    <Routes key={session}>
      <Route path="/" element={<Home />} />
      <Route path="/pdf" element={<ChatPdf />} />
      <Route path="/how-it-works" element={<HowItWorks />} />
      {LANDINGS.map((page) => <Route key={page.path} path={page.path} element={<LandingPage page={page} />} />)}
      <Route path="/3eye/*" element={<AdminGate />} />
      <Route path="*" element={<NotFound />} />
    </Routes>
  )
}
