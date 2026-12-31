import DropZone from '../../components/DropZone.jsx'
import PickedBox from '../../components/PickedBox.jsx'

/** The landing, picked and signin steps: only the inside of the card changes. */
export default function Landing({ step, file, busy, onFile, onContinue, onSignIn }) {
  return (
    <>
      <h1 className="title pdf-title">Ask your PDF. <span className="accent">Get the page.</span></h1>
      <p className="lede">Drop in a document and ask it anything. Every answer points to the page it came from.</p>
      <section className="card upload-card">
        {step === 'landing'
          ? <DropZone onFile={onFile} />
          : (
            <PickedBox file={file} google={step === 'signin'} busy={busy}
              onFile={onFile} onContinue={onContinue} onSignIn={onSignIn} />
          )}
      </section>
      <p className="fine">1 document and 1 question free · private to your account · never used for training</p>
    </>
  )
}
