/** A PDF chosen on a landing page, on its way to /pdf. Held in memory only. */
let held = null

export const handOff = (file) => { held = file }

export function takeHandoff() {
  const file = held
  held = null
  return file
}
