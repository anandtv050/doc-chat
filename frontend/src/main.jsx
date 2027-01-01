import { createRoot, hydrateRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'

import './styles/tokens.css'
import './styles/base.css'
import Root from './Root.jsx'

// Left over from earlier versions; a tab open since then could still hold a sign-in token.
for (const key of ['docchat_token', 'docchat_last_answer']) sessionStorage.removeItem(key)
localStorage.removeItem('docchat_split')

const container = document.getElementById('root')
const app = <Root Router={BrowserRouter} />
// Public pages arrive already rendered; the others start empty.
if (container.hasChildNodes()) hydrateRoot(container, app)
else createRoot(container).render(app)
