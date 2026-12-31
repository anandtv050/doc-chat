import { useCallback, useEffect, useRef, useState } from 'react'

import * as api from '../api.js'
import Footer from '../components/Footer.jsx'
import Header from '../components/Header.jsx'
import { loadAnswer, saveAnswer } from '../lastAnswer.js'
import { clearPendingFile, loadPendingFile, savePendingFile } from '../pendingFile.js'
import { useMe } from '../useMe.js'
import Chat from './steps/Chat.jsx'
import Landing from './steps/Landing.jsx'
import Reading from './steps/Reading.jsx'
import './ChatPdf.css'

const POLL_MS = 1000

/** One page, several steps: loading → landing → picked → signin → reading → ready → answer → paywall. */
export default function ChatPdf() {
  const [step, setStep] = useState(api.getToken() ? 'loading' : 'landing')
  const { me, setMe, refresh } = useMe()
  const [file, setFile] = useState(null) // the PDF picked in this browser, if any
  const [doc, setDoc] = useState(null)
  const [busy, setBusy] = useState(false)
  const [lockedQuestion, setLockedQuestion] = useState('') // waiting behind the paywall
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
    setBusy(true)
    setNotice('')
    try {
      const { document_id: id } = await api.uploadDocument(picked)
      await clearPendingFile()
      setFile(picked)
      setDoc({ id, file_name: picked.name, status: 'processing' })
      setStep('reading')
      await refresh()
    } catch (error) {
      if (error.status === 402) {
        await clearPendingFile()
        await openExisting()
        setNotice('The free plan covers one document. This is the one you already uploaded.')
      } else {
        // Keep the saved file on 401 so it uploads after signing in again.
        const rejected = error.status === 400 || error.status === 413
        if (rejected) await clearPendingFile()
        // Anything else (offline, server error) keeps the file so "Continue" can retry.
        if (error.status !== 401) setStep(rejected ? 'landing' : 'picked')
        handleError(error)
      }
    } finally {
      setBusy(false)
    }
  }, [handleError, openExisting, refresh])

  // On arrival (including back from Google): restore the saved file or the existing document.
  useEffect(() => {
    if (started.current) return // StrictMode runs effects twice; upload only once
    started.current = true

    async function start() {
      // Signed out, a fresh load or refresh starts over at the drop box. A held file
      // is only for coming back from Google with a token.
      if (!api.getToken()) {
        await clearPendingFile().catch(() => {})
        return setStep('landing')
      }
      const pending = await loadPendingFile().catch(() => null)
      if (pending) setFile(pending)
      await refresh()
      if (pending) await upload(pending)
      else await openExisting()
    }
    start().catch(handleError)
  }, [upload, openExisting, handleError, refresh])

  // While the document is being read, ask for progress about once a second.
  const reading = step === 'reading' && doc?.status === 'processing'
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
    setFile(picked)
    setStep((current) => (current === 'signin' ? 'signin' : 'picked'))
    // Signed out: hold it now, so it survives signing in through the header's "Sign in" too.
    if (!api.getToken()) await savePendingFile(picked).catch(() => {})
  }

  function proceed() {
    if (api.getToken()) return upload(file)
    setStep('signin')
  }

  async function signIn() {
    setBusy(true)
    try {
      if (file) await savePendingFile(file) // must be stored before we leave the page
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
    setStep('landing')
  }

  // Coming back with the browser's Back button from Google restores a frozen page.
  useEffect(() => {
    const unfreeze = (event) => event.persisted && setBusy(false)
    window.addEventListener('pageshow', unfreeze)
    return () => window.removeEventListener('pageshow', unfreeze)
  }, [])

  const free = me?.plan === 'free'
  const used = free && me.questions_used >= 1
  let inputLabel = free ? '1 free question on this document' : 'Ask anything about this document'
  if (used) inputLabel = 'Your free question is used. The next one is part of the $5 plan.'

  return (
    <>
      <Header />
      <main className="page">
        <p className="notice" role="status">{notice}</p>
        {step === 'loading' && <p className="fine">Loading…</p>}
        {['landing', 'picked', 'signin'].includes(step) && (
          <Landing step={step} file={file} busy={busy} onFile={pick} onContinue={proceed} onSignIn={signIn} />
        )}
        {step === 'reading' && <Reading doc={doc} file={file} onRetry={reset} />}
        {['ready', 'answer', 'paywall'].includes(step) && (
          <Chat
            doc={doc} file={file} exchange={exchange} busy={busy} inputLabel={inputLabel} onAsk={askQuestion}
            lockedQuestion={step === 'paywall' ? lockedQuestion : ''}
            onNotNow={() => setStep(exchange ? 'answer' : 'ready')}
          />
        )}
      </main>
      <Footer />
    </>
  )
}
