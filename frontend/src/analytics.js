/**
 * Microsoft Clarity. The server names the project in a meta tag, only in production and only on
 * pages that may be measured (never /3eye). Documents must not be recorded: everything that can
 * show one carries data-clarity-mask="true". Nobody is asked about cookies, so consent is always
 * denied: Clarity sets none.
 */
export const clarityId = () => (typeof document === 'undefined'
  ? null
  : document.querySelector('meta[name="docchat-clarity"]')?.content || null)

/** Loads the tag once. The refusal is queued first, so it applies from the first moment. */
export function startClarity() {
  const id = clarityId()
  if (!id || window.clarity) return
  /* The official Clarity tag, as a module: our CSP allows no inline script. */
  ;(function (c, l, a, r, i) {
    c[a] = c[a] || function () { (c[a].q = c[a].q || []).push(arguments) }
    c[a]('consentv2', { ad_Storage: 'denied', analytics_Storage: 'denied' })
    const t = l.createElement(r)
    t.async = 1
    t.src = 'https://www.clarity.ms/tag/' + i
    const y = l.getElementsByTagName(r)[0]
    y.parentNode.insertBefore(t, y)
  })(window, document, 'clarity', 'script', id)
}
