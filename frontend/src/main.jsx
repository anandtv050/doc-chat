import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'

import './styles/tokens.css'
import './styles/base.css'
import App from './App.jsx'
import ErrorBoundary from './components/ErrorBoundary.jsx'
import MeProvider from './MeProvider.jsx'

// Left over from earlier versions; a tab open since then could still hold a sign-in token.
for (const key of ['docchat_token', 'docchat_last_answer']) sessionStorage.removeItem(key)
localStorage.removeItem('docchat_split')

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <ErrorBoundary>
      <BrowserRouter>
        <MeProvider>
          <App />
        </MeProvider>
      </BrowserRouter>
    </ErrorBoundary>
  </StrictMode>,
)
