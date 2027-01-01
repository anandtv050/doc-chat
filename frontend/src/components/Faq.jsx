import './Faq.css'

/** The same questions are sent to search engines as FAQPage JSON-LD (see prerender.js). */
export default function Faq({ faqs }) {
  return (
    <section className="faq" aria-labelledby="faq-title">
      <h2 id="faq-title">Questions and answers</h2>
      {faqs.map(({ q, a }) => (
        <div key={q}>
          <h3>{q}</h3>
          <p>{a}</p>
        </div>
      ))}
    </section>
  )
}
