/** Used only by prerender.js, at build time. */
import { renderToString } from 'react-dom/server'
import { StaticRouter } from 'react-router-dom'

import { PAGES, SITE_URL } from './content/pages.js'
import Root from './Root.jsx'

export { PAGES, SITE_URL }
export const render = (path) => renderToString(<Root Router={StaticRouter} location={path} />)
