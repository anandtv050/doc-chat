/**
 * Keeps the chosen PDF in IndexedDB only while the browser is away at Google:
 * written on "Continue with Google", deleted once used.
 */
const STORE = 'files'
const KEY = 'pending'
// An abandoned file is not uploaded into whoever signs in on this browser later.
const MAX_AGE_MS = 15 * 60 * 1000

function open() {
  return new Promise((resolve, reject) => {
    const request = indexedDB.open('docchat', 1)
    request.onupgradeneeded = () => request.result.createObjectStore(STORE)
    request.onsuccess = () => resolve(request.result)
    request.onerror = () => reject(request.error)
  })
}

async function run(mode, action) {
  const db = await open()
  return new Promise((resolve, reject) => {
    const transaction = db.transaction(STORE, mode)
    const request = action(transaction.objectStore(STORE))
    transaction.oncomplete = () => { db.close(); resolve(request.result) }
    transaction.onerror = transaction.onabort = () => { db.close(); reject(transaction.error) }
  })
}

export const savePendingFile = (file) =>
  run('readwrite', (store) => store.put({ file, savedAt: Date.now() }, KEY))

export const clearPendingFile = () => run('readwrite', (store) => store.delete(KEY))

export async function loadPendingFile() {
  const saved = await run('readonly', (store) => store.get(KEY))
  if (!saved) return null
  if (Date.now() - saved.savedAt > MAX_AGE_MS) {
    await clearPendingFile()
    return null
  }
  return saved.file
}
