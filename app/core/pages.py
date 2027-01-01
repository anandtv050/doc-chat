"""Which addresses search engines may index, and where Clarity may run."""

SITE_URL = "https://docchat.co-mate.tech"

# The prerendered pages. Keep in step with frontend/src/content/pages.js (a test compares them).
PUBLIC_PAGES = (
    "/",
    "/how-it-works",
    "/chat-with-pdf",
    "/summarize-pdf-with-page-numbers",
    "/ask-questions-employee-handbook",
    "/ask-questions-lease-agreement",
    "/research-paper-qa-with-citations",
    "/chatpdf-alternative",
)
APP_PAGE = "/pdf"

# Files that go with the public pages.
PUBLIC_FILES = ("/robots.txt", "/sitemap.xml", "/favicon.svg", "/og.png")

CLARITY_ID = "10245581628"


def indexable(path: str) -> bool:
    """Anything not listed (the app, the API, sign-in, the panel, unknown addresses) is not."""
    return path in PUBLIC_PAGES or path in PUBLIC_FILES or path.startswith("/assets/")


def measured(path: str) -> bool:
    """Pages that may load Clarity. Never the panel, and not unknown addresses, which include it."""
    return path in PUBLIC_PAGES or path == APP_PAGE
