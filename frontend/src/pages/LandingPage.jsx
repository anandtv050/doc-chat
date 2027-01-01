import { Link, useNavigate } from 'react-router-dom'

import DropZone from '../components/DropZone.jsx'
import Faq from '../components/Faq.jsx'
import FineLine from '../components/FineLine.jsx'
import Footer from '../components/Footer.jsx'
import Header from '../components/Header.jsx'
import { handOff } from '../handoff.js'
import './LandingPage.css'

/** One search landing page: the upload box first, then the copy from content/pages.js. */
export default function LandingPage({ page }) {
  const navigate = useNavigate()

  function onFile(file) {
    handOff(file)
    navigate('/pdf')
  }

  return (
    <>
      <Header />
      <main className="page">
        <h1 className="title">{page.h1}</h1>
        <p className="lede">{page.lede}</p>
        <section className="card upload-card" aria-label="Upload a PDF">
          <DropZone onFile={onFile} />
        </section>
        <FineLine />

        <article className="landing prose">
          <h2>{page.stepsTitle}</h2>
          <ol>
            {page.steps.map((step) => <li key={step.title}><strong>{step.title}.</strong> {step.text}</li>)}
          </ol>
          {page.sections.map((section) => (
            <section key={section.h2}>
              <h2>{section.h2}</h2>
              {section.paragraphs.map((text) => <p key={text}>{text}</p>)}
              {section.list && <ul>{section.list.map((item) => <li key={item}>{item}</li>)}</ul>}
              {section.table && <Table {...section.table} />}
            </section>
          ))}
          <Faq faqs={page.faqs} />
          <div className="landing-cta">
            <h2>{page.ctaTitle}</h2>
            <Link className="btn btn-primary" to={page.cta.to}>{page.cta.label}</Link>
          </div>
        </article>
      </main>
      <Footer guides />
    </>
  )
}

function Table({ head, rows }) {
  return (
    <div className="landing-table">
      <table>
        <thead>
          <tr>{head.map((cell, i) => (cell ? <th key={i} scope="col">{cell}</th> : <td key={i} />))}</tr>
        </thead>
        <tbody>
          {rows.map(([label, ...cells]) => (
            <tr key={label}><th scope="row">{label}</th>{cells.map((cell, i) => <td key={i}>{cell}</td>)}</tr>
          ))}
        </tbody>
      </table>
    </div>
  )
}
