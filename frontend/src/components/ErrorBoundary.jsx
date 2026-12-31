import { Component } from 'react'

import './ErrorBoundary.css'

/** A render error anywhere below shows a calm message instead of a blank page. */
export default class ErrorBoundary extends Component {
  state = { failed: false }

  static getDerivedStateFromError() {
    return { failed: true }
  }

  componentDidCatch(error, info) {
    console.error('Page crashed:', error, info.componentStack)
  }

  render() {
    if (!this.state.failed) return this.props.children
    return (
      <main className="page">
        <section className="card crash" role="alert">
          <h1>Something went wrong.</h1>
          <p>Reload the page.</p>
          <button type="button" className="btn btn-primary" onClick={() => window.location.reload()}>Reload</button>
        </section>
      </main>
    )
  }
}
