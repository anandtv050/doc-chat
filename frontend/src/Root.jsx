import { StrictMode } from 'react'

import App from './App.jsx'
import ErrorBoundary from './components/ErrorBoundary.jsx'
import MeProvider from './MeProvider.jsx'

/** The same tree in the browser and in the prerender, which differ only in the router. */
export default function Root({ Router, ...routerProps }) {
  return (
    <StrictMode>
      <ErrorBoundary>
        <Router {...routerProps}>
          <MeProvider>
            <App />
          </MeProvider>
        </Router>
      </ErrorBoundary>
    </StrictMode>
  )
}
