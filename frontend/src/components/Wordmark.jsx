import { Link } from 'react-router-dom'
import './Wordmark.css'

export default function Wordmark() {
  return (
    <Link to="/" className="wordmark">
      docchat<span className="dot">.</span>
    </Link>
  )
}
