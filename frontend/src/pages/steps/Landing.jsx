import DropZone from '../../components/DropZone.jsx'
import SignInBox from '../../components/SignInBox.jsx'

/** The landing and signin steps. */
export default function Landing({ signingIn, file, busy, onFile, onSignIn }) {
  return (
    <>
      <h1 className="title pdf-title">Ask your PDF. <span className="accent">Get the page.</span></h1>
      <p className="lede">Drop in a document and ask it anything. Every answer points to the page it came from.</p>
      <section className="card upload-card">
        {signingIn
          ? <SignInBox file={file} busy={busy} onFile={onFile} onSignIn={onSignIn} />
          : <DropZone onFile={onFile} />}
      </section>
      <p className="fine">1 document and 1 question free · private to your account · never used for training</p>
    </>
  )
}
