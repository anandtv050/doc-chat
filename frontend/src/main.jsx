import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'

import './styles/tokens.css'
import './styles/base.css'
import { takeTokenFromUrl } from './api.js'
import App from './App.jsx'
import ErrorBoundary from './components/ErrorBoundary.jsx'
import MeProvider from './MeProvider.jsx'

takeTokenFromUrl() // before the router reads the address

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
