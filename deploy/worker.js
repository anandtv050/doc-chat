// The Cloudflare Worker in front of the app container: it starts the container,
// hands it the settings and passes every request through.
import { Container, getContainer } from '@cloudflare/containers'
import { env } from 'cloudflare:workers'

// Secrets and variables of this Worker that the app reads.
const SETTINGS = [
  'DATABASE_URL', 'JWT_SECRET', 'JWT_EXPIRE_HOURS',
  'GOOGLE_CLIENT_ID', 'GOOGLE_CLIENT_SECRET', 'GOOGLE_REDIRECT_URI', 'FRONTEND_URL',
  'AZURE_OPENAI_ENDPOINT', 'AZURE_OPENAI_API_KEY', 'AZURE_OPENAI_CHAT_DEPLOYMENT', 'OPENAI_API_VERSION',
  'CHUNK_SIZE', 'CHUNK_OVERLAP', 'TOP_K', 'MIN_SIMILARITY', 'INGEST_TIMEOUT_SECONDS',
]

export class DocchatContainer extends Container {
  defaultPort = 8000
  sleepAfter = '20m' // stops (and stops costing) after this long without a request
  enableInternet = true // the database, Google and Azure
  envVars = Object.fromEntries(SETTINGS.filter((name) => env[name]).map((name) => [name, env[name]]))

  async fetch(request) {
    // A cold start loads the embedding model, which takes longer than the default wait.
    await this.startAndWaitForPorts({ ports: this.defaultPort, cancellationOptions: { portReadyTimeoutMS: 120_000 } })
    return super.fetch(request)
  }
}

export default {
  fetch(request, env) {
    const headers = new Headers(request.headers)
    // For the app's per-address rate limits. Overwritten, so a visitor cannot choose it.
    headers.set('X-Forwarded-For', request.headers.get('CF-Connecting-IP') ?? '')
    headers.set('X-Forwarded-Proto', 'https')
    // One instance: rate limits are counted inside it.
    return getContainer(env.APP).fetch(new Request(request, { headers }))
  },
}
