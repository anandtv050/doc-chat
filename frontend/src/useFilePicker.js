import { useRef, useState } from 'react'

const MAX_MB = 25

const accepts = (file) =>
  file.name.toLowerCase().endsWith('.pdf') && file.size > 0 && file.size <= MAX_MB * 1024 * 1024

/**
 * Makes an element a drop target that can also open the file picker.
 * Spread `dropProps` on the element and `inputProps` on a hidden <input> inside it.
 */
export function useFilePicker(onFile) {
  const input = useRef(null)
  const [over, setOver] = useState(false)
  const [error, setError] = useState('')

  function take(file) {
    if (!file) return
    if (!accepts(file)) return setError(`Please choose a PDF up to ${MAX_MB} MB.`)
    setError('')
    onFile(file)
  }

  const open = () => input.current.click()

  const dropProps = {
    onClick: (e) => {
      // Buttons and links inside keep their own action.
      if (!e.target.closest('a, button, input')) open()
    },
    onDragOver: (e) => { e.preventDefault(); setOver(true) },
    onDragLeave: (e) => { if (!e.currentTarget.contains(e.relatedTarget)) setOver(false) },
    onDrop: (e) => { e.preventDefault(); setOver(false); take(e.dataTransfer.files[0]) },
  }

  const inputProps = {
    ref: input,
    type: 'file',
    hidden: true,
    accept: 'application/pdf,.pdf',
    onChange: (e) => { take(e.target.files[0]); e.target.value = '' },
  }

  return { over, error, open, dropProps, inputProps }
}
