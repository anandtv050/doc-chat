import { Link } from 'react-router-dom'

import './Footer.css'

/** Phones only: the links that do not fit in the header. */
export default function Footer() {
  return (
    <footer className="footer">
      <Link to="/how-it-works">How it works</Link>
      <Link to="/how-it-works#pricing">Pricing</Link>
    </footer>
  )
}
