import { Link } from 'react-router-dom'

import DropZone from '../components/DropZone.jsx'
import Header from '../components/Header.jsx'
import './ChatPdf.css'

export default function ChatPdf() {
  return (
    <>
      <Header>
        <Link to="/how-it-works">How it works</Link>
        <Link to="/how-it-works#pricing">Pricing</Link>
      </Header>
      <main className="page">
        <h1 className="title">Ask your PDF. <span className="accent">Get the page.</span></h1>
        <p className="lede">Drop in a document and ask it anything. Every answer points to the page it came from.</p>
        <section className="card">
          <DropZone onFile={() => {}} />
        </section>
        <p className="fine">1 document and 1 question free · private to your account · never used for training</p>
      </main>
    </>
  )
}
