import PdfPane from '../../components/PdfPane.jsx'
import SuggestedQuestions from '../../components/SuggestedQuestions.jsx'

export default function Chat({ doc, file }) {
  return (
    <div className="split">
      <section className="panel">
        <div className="pane-bar mono">{doc.file_name}</div>
        <div className="panel-body">
          <h1>Ready. What would you like to know?</h1>
          <p className="hint">Pick one to start, or type your own below.</p>
          <SuggestedQuestions questions={doc.suggested_questions} onPick={() => {}} />
        </div>
      </section>
      <PdfPane documentId={doc.id} file={file} total={doc.page_count} />
    </div>
  )
}
