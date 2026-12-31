import { useCallback, useEffect, useRef, useState } from 'react'

import * as api from '../api.js'
import Footer from '../components/Footer.jsx'
import Header from '../components/Header.jsx'
import { loadAnswer, saveAnswer } from '../lastAnswer.js'
import { clearPendingFile, loadPendingFile, savePendingFile } from '../pendingFile.js'
import { useMe } from '../useMe.js'
import Landing from './steps/Landing.jsx'
import Workspace from './steps/Workspace.jsx'
import './ChatPdf.css'

const POLL_MS = 1000

/** One page, several steps: loading → landing → signin → reading → ready → answer → paywall. */
export default function ChatPdf() {
  const [step, setStep] = useState('loading') // until we know who is signed in
  const { me, loading, setMe, refresh } = useMe()
  const [file, setFile] = useState(null) // the PDF picked in this browser, if any
  const [doc, setDoc] = useState(null)
  const [busy, setBusy] = useState(false)
  const [lockedQuestion, setLockedQuestion] = useState('') // waiting behind the paywall
  const [upgrade, setUpgrade] = useState(false) // "New document" on the free plan
  const [notice, setNotice] = useState('')
  const [exchange, setExchange] = useState(null) // { question, answer, pages }
  const started = useRef(false)

  const handleError = useCallback((error) => {
    if (error.status === 401) {
      setMe(null)
      setStep('signin')
    } else {
      setNotice(error.message)
    }
  }, [setMe])

  const openDocument = useCallback(async (id) => {
    const next = await api.getDocument(id)
    const last = loadAnswer(id)
    setDoc(next)
    setExchange(last)
    if (next.status !== 'ready') return setStep('reading')
    setStep(last ? 'answer' : 'ready')
  }, [])

  /** The free plan's one document is already used: show that one instead. */
  const openExisting = useCallback(async () => {
    const existing = (await api.listDocuments()).find((d) => d.status !== 'failed')
    if (!existing) return setStep('landing')
    setFile(null)
    await openDocument(existing.id)
  }, [openDocument])

  const upload = useCallback(async (picked) => {
    setNotice('')
    setFile(picked)
    setDoc({ file_name: picked.name, status: 'processing' }) // no id until the server has it
    setStep('reading')
    try {
      const { document_id: id } = await api.uploadDocument(picked)
      await clearPendingFile().catch(() => {})
      setDoc({ id, file_name: picked.name, status: 'processing' })
      await refresh()
    } catch (error) {
      await clearPendingFile().catch(() => {})
      if (error.status === 402) {
        await openExisting()
        setNotice('The free plan covers one document. This is the one you already uploaded.')
      } else {
        setDoc(null)
        setStep('landing')
        handleError(error) // an expired sign-in moves on to the Google button
      }
    }
  }, [handleError, openExisting, refresh])

  // On arrival (including back from Google): restore the saved file or the existing document.
  useEffect(() => {
    // Wait for the session check. StrictMode runs effects twice; upload only once.
    if (loading || started.current) return
    started.current = true

    async function start() {
      // Signed out, a fresh load or refresh starts over at the drop box. A held file
      // is only for coming back from Google with a token.
      if (!me) {
        await clearPendingFile().catch(() => {})
        return setStep('landing')
      }
      const pending = await loadPendingFile().catch(() => null)
      if (pending) setFile(pending)
      if (pending) await upload(pending)
      else await openExisting()
    }
    start().catch(handleError)
  }, [loading, me, upload, openExisting, handleError])

  // While the document is being read, ask for progress about once a second.
  const reading = step === 'reading' && doc?.status === 'processing' && Boolean(doc.id)
  useEffect(() => {
    if (!reading) return undefined
    let timer
    let stopped = false
    async function poll() {
      try {
        const next = await api.getDocument(doc.id)
        if (stopped) return
        setDoc(next)
        if (next.status === 'ready') return setStep('ready')
        if (next.status === 'failed') return
      } catch (error) {
        if (error.status === 401 || error.status === 404) return handleError(error)
      }
      if (!stopped) timer = setTimeout(poll, POLL_MS)
    }
    timer = setTimeout(poll, POLL_MS)
    return () => { stopped = true; clearTimeout(timer) }
  }, [reading, doc?.id, handleError])

  /** Returns the result, or null when the question was not answered. */
  async function askQuestion(question) {
    const before = { exchange, step }
    setBusy(true)
    setNotice('')
    setExchange({ question })
    setStep('answer')
    try {
      const result = await api.ask(question, doc.id)
      const answered = { question, answer: result.answer, pages: result.pages }
      setExchange(answered)
      saveAnswer(doc.id, answered)
      refresh().catch(() => {}) // update the counter without delaying the page jump
      return result
    } catch (error) {
      setExchange(before.exchange)
      if (error.status === 402) {
        setLockedQuestion(question)
        setStep('paywall')
      } else {
        setStep(before.step)
        handleError(error)
      }
      return null
    } finally {
      setBusy(false)
    }
  }

  async function pick(picked) {
    setNotice('')
    await clearPendingFile().catch(() => {}) // a file held for an earlier sign-in is out of date
    if (me) return upload(picked)
    setFile(picked)
    setStep('signin')
  }

  async function signIn() {
    setBusy(true)
    try {
      // The only place the file is stored: just before leaving for Google.
      if (file) await savePendingFile(file)
    } catch {
      setBusy(false)
      setNotice('Your browser could not hold the file during sign-in. Allow site storage and try again.')
      return
    }
    window.location.assign(api.LOGIN_URL)
  }

  async function reset() {
    await clearPendingFile().catch(() => {})
    setFile(null)
    setDoc(null)
    setExchange(null)
    setNotice('')
    setUpgrade(false)
    setStep('landing')
  }

  /** A failed upload does not count, so only a readable document uses up the free one. */
  function newDocument() {
    if (me?.plan === 'free' && doc.status !== 'failed') setUpgrade(true)
    else reset()
  }

  // Coming back with the browser's Back button from Google restores a frozen page.
  useEffect(() => {
    const unfreeze = (event) => {
      if (!event.persisted) return
      setBusy(false)
      if (!me) clearPendingFile().catch(() => {}) // came back without signing in
    }
    window.addEventListener('pageshow', unfreeze)
    return () => window.removeEventListener('pageshow', unfreeze)
  }, [me])

  const free = me?.plan === 'free'
  const used = free && me.questions_used >= 1
  let inputLabel = free ? '1 free question on this document' : 'Ask anything about this document'
  if (used) inputLabel = 'Your free question is used. The next one is part of the $5 plan.'

  const inWorkspace = ['reading', 'ready', 'answer', 'paywall'].includes(step)

  return (
    <div className={inWorkspace ? 'workspace' : undefined}>
      <Header
        workspace={inWorkspace ? { name: doc.file_name, pages: doc.page_count, onNewDocument: newDocument } : null}
      />
      {inWorkspace ? (
        <main className="workspace-body">
          <Workspace
            step={step} doc={doc} file={file} notice={notice} onRetry={reset}
            upgrade={upgrade} onCloseUpgrade={() => setUpgrade(false)}
            exchange={exchange} busy={busy} inputLabel={inputLabel} onAsk={askQuestion}
            lockedQuestion={step === 'paywall' ? lockedQuestion : ''}
            onNotNow={() => setStep(exchange ? 'answer' : 'ready')}
          />
        </main>
      ) : (
        <>
          <main className="page">
            <p className="notice" role="status">{notice}</p>
            {step === 'loading'
              ? <p className="fine">Loading…</p>
              : <Landing signingIn={step === 'signin'} file={file} busy={busy} onFile={pick} onSignIn={signIn} />}
          </main>
          <Footer />
        </>
      )}
    </div>
  )
}
