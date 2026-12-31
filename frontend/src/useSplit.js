import { useState } from 'react'

const KEY = 'docchat:split'
const DEFAULT_CHAT_SHARE = 0.55

/** The chat pane's share of the width (the PDF gets the rest), remembered in this browser. */
export function useSplit() {
  const [share, setShare] = useState(() => {
    const saved = Number(localStorage.getItem(KEY))
    return saved > 0 && saved < 1 ? saved : DEFAULT_CHAT_SHARE
  })
  function save(next) {
    setShare(next)
    localStorage.setItem(KEY, next.toFixed(4))
  }
  return [share, save]
}
