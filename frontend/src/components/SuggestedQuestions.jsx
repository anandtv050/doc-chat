import { ArrowIcon } from './icons.jsx'
import './SuggestedQuestions.css'

export default function SuggestedQuestions({ questions = [], onPick, disabled }) {
  return (
    <ul className="suggested">
      {questions.map((question) => (
        <li key={question}>
          <button type="button" onClick={() => onPick(question)} disabled={disabled}>
            <span>{question}</span>
            <ArrowIcon />
          </button>
        </li>
      ))}
    </ul>
  )
}
