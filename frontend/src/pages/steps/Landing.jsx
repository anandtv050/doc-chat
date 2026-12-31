import DropZone from '../../components/DropZone.jsx'

export default function Landing({ onFile }) {
  return (
    <>
      <h1 className="title">Ask your PDF. <span className="accent">Get the page.</span></h1>
      <p className="lede">Drop in a document and ask it anything. Every answer points to the page it came from.</p>
      <section className="card">
        <DropZone onFile={onFile} />
      </section>
      <p className="fine">1 document and 1 question free · private to your account · never used for training</p>
    </>
  )
}
