/**
 * After `vite build`: writes real HTML with its own tags for every public page, plus sitemap.xml.
 *   dist/pages/<name>.html   the public pages
 *   dist/app.html            the empty shell for /pdf, /3eye and unknown addresses (noindex)
 */
import { mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'

import { PAGES, SITE_URL, render } from './dist-ssr/entry-server.js'

const here = (path) => fileURLToPath(new URL(path, import.meta.url))
const shell = readFileSync(here('dist/index.html'), 'utf8')
const HEAD_END = '</head>'
const EMPTY_ROOT = '<div id="root"></div>'
if (!shell.includes(HEAD_END) || !shell.includes(EMPTY_ROOT) || !shell.includes('<title>docchat</title>')) {
  throw new Error('index.html no longer matches what prerender.js replaces')
}

const escape = (text) => text.replace(/&/g, '&amp;').replace(/"/g, '&quot;').replace(/</g, '&lt;')
// "<" would let text end the script element early.
const jsonLd = (data) => `<script type="application/ld+json">${JSON.stringify(data).replace(/</g, '\\u003c')}</script>`

const offer = (name, price, comingSoon) => ({
  '@type': 'Offer', name, price, priceCurrency: 'USD',
  ...(comingSoon && { description: 'Monthly plan, coming soon' }),
})

const application = {
  '@context': 'https://schema.org',
  '@type': 'SoftwareApplication',
  name: 'docchat',
  url: `${SITE_URL}/`,
  applicationCategory: 'BusinessApplication',
  operatingSystem: 'Web',
  offers: [offer('Free', '0'), offer('Plus', '5', true), offer('Pro', '12', true)],
}

const faqPage = (faqs) => ({
  '@context': 'https://schema.org',
  '@type': 'FAQPage',
  mainEntity: faqs.map(({ q, a }) => ({
    '@type': 'Question', name: q, acceptedAnswer: { '@type': 'Answer', text: a },
  })),
})

function head({ path, title, description, faqs }) {
  if (title.length >= 60 || description.length >= 155) throw new Error(`${path}: title or description too long`)
  const url = SITE_URL + path
  const image = `${SITE_URL}/og.png`
  const tag = (kind, name, content) => `<meta ${kind}="${name}" content="${escape(content)}" />`
  return [
    `<title>${escape(title)}</title>`,
    tag('name', 'description', description),
    `<link rel="canonical" href="${url}" />`,
    tag('property', 'og:type', 'website'),
    tag('property', 'og:site_name', 'docchat'),
    tag('property', 'og:title', title),
    tag('property', 'og:description', description),
    tag('property', 'og:url', url),
    tag('property', 'og:image', image),
    tag('property', 'og:image:width', '1200'),
    tag('property', 'og:image:height', '630'),
    tag('property', 'og:image:alt', 'docchat: ask your PDF, get the page'),
    tag('name', 'twitter:card', 'summary_large_image'),
    tag('name', 'twitter:title', title),
    tag('name', 'twitter:description', description),
    tag('name', 'twitter:image', image),
    jsonLd(application),
    jsonLd(faqPage(faqs)),
  ].join('\n    ')
}

const fileName = (path) => (path === '/' ? 'home' : path.slice(1))

mkdirSync(here('dist/pages'), { recursive: true })
for (const page of PAGES) {
  // Functions, not strings: "$5" in the copy must not be read as a replacement pattern.
  const html = shell
    .replace('<title>docchat</title>', () => head(page))
    .replace(EMPTY_ROOT, () => `<div id="root">${render(page.path)}</div>`)
  writeFileSync(here(`dist/pages/${fileName(page.path)}.html`), html)
}

writeFileSync(here('dist/app.html'), shell.replace(HEAD_END, () => `  <meta name="robots" content="noindex" />\n  ${HEAD_END}`))
rmSync(here('dist/index.html')) // one file per address: nothing serves a generic index
writeFileSync(here('dist/sitemap.xml'), [
  '<?xml version="1.0" encoding="UTF-8"?>',
  '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
  ...PAGES.map((page) => `  <url><loc>${SITE_URL}${page.path}</loc></url>`),
  '</urlset>',
  '',
].join('\n'))
rmSync(here('dist-ssr'), { recursive: true })
console.log(`Prerendered ${PAGES.length} pages.`)
