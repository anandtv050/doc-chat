import { Link } from 'react-router-dom'

import { LANDINGS } from '../content/pages.js'
import './Footer.css'

/** `guides` adds the links to the landing pages. The other two are the header's links, for phones. */
export default function Footer({ guides }) {
  return (
    <footer className="footer">
      {guides && (
        <nav className="footer-guides" aria-label="Guides">
          {LANDINGS.map((page) => <Link key={page.path} to={page.path}>{page.link}</Link>)}
        </nav>
      )}
      <nav className="footer-main" aria-label="About">
        <Link to="/how-it-works">How it works</Link>
        <Link to="/how-it-works#pricing">Pricing</Link>
      </nav>
    </footer>
  )
}
