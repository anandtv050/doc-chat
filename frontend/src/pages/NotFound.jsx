import { Link } from 'react-router-dom'

import Header from '../components/Header.jsx'

export default function NotFound() {
  return (
    <>
      <Header />
      <main className="page">
        <h1 className="title">Page not found</h1>
        <p className="lede">There is nothing at this address.</p>
        <p className="fine"><Link to="/" className="link">Back to Home</Link></p>
      </main>
    </>
  )
}
