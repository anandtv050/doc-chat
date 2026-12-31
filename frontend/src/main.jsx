import { StrictMode } from 'react'
import { createRoot } from 'react-dom/client'
import { BrowserRouter } from 'react-router-dom'

import { takeTokenFromUrl } from './api.js'
import App from './App.jsx'
import './styles/tokens.css'
import './styles/base.css'

takeTokenFromUrl() // before the router reads the address

createRoot(document.getElementById('root')).render(
  <StrictMode>
    <BrowserRouter>
      <App />
    </BrowserRouter>
  </StrictMode>,
)
