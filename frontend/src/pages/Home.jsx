import { Link } from 'react-router-dom'

import Header from '../components/Header.jsx'
import ToolCard from '../components/ToolCard.jsx'
import { ConnectIcon, FilesIcon, PdfIcon, RowsIcon, SummaryIcon, TableIcon } from '../components/icons.jsx'
import './Home.css'

const TOOLS = [
  { title: 'Chat with PDF', icon: <PdfIcon />, to: '/pdf', text: 'Ask a question and get the answer with the page it came from.' },
  { title: 'Summarize PDF', icon: <SummaryIcon />, text: 'A short summary of a long document, with page references.' },
  { title: 'Chat with Excel', icon: <TableIcon />, text: 'Ask questions about the sheets in an Excel workbook.' },
  { title: 'Chat with CSV', icon: <RowsIcon />, text: 'Ask questions about rows and columns in a CSV file.' },
  { title: 'Ask across many files', icon: <FilesIcon />, text: 'One question, answered from all of your documents at once.' },
  { title: 'Connect your systems', icon: <ConnectIcon />, text: 'Link your storage and tools so answers come from live data.' },
]

export default function Home() {
  return (
    <>
      <Header>
        <Link to="/how-it-works">How it works</Link>
        <Link to="/how-it-works#pricing">Pricing</Link>
        <Link to="/pdf">Sign in</Link>
      </Header>
      <main className="page">
        <h1 className="title">Get answers from your documents.</h1>
        <p className="lede">Pick a tool. Every answer points to where it came from.</p>
        <section className="tool-grid" aria-label="Tools">
          {TOOLS.map((tool) => <ToolCard key={tool.title} {...tool} />)}
        </section>
        <p className="fine">1 document and 1 question free · private to your account · never used for training</p>
      </main>
    </>
  )
}
