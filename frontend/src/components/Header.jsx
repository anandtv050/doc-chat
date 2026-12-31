import './Header.css'
import Wordmark from './Wordmark.jsx'

/** Wordmark on the left; whatever the page passes in goes on the right. */
export default function Header({ children }) {
  return (
    <header className="header">
      <Wordmark />
      <nav className="header-nav">{children}</nav>
    </header>
  )
}
