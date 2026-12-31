"""Reads one PDF, in its own process: a file that crashes or hangs the parser takes only
this process with it. It is given no secrets and writes its result to stdout.

    python -m pipeline.ingestion.parse_worker <path> <document_id> <max_pages or 0>
"""
import json
import sys

import pymupdf

from pipeline.ingestion.pdf_loader import load_pdf


def read(path: str, document_id: str, max_pages: int) -> dict:
    """{"pages": [...]}, or {"rejected": why} with a message fit for the user."""
    with pymupdf.open(path, filetype="pdf") as pdf:
        if pdf.needs_pass or pdf.is_encrypted or pdf.metadata.get("encryption"):
            return {"rejected": "This PDF is encrypted or password-protected. Save an unprotected copy and try again."}
        if max_pages and pdf.page_count > max_pages:
            return {"rejected": f"This PDF has {pdf.page_count} pages. Your plan reads up to {max_pages}."}
    return {"pages": [page.model_dump() for page in load_pdf(path, document_id)]}


if __name__ == "__main__":
    pymupdf.TOOLS.mupdf_display_errors(False)  # stdout is for the result only
    pymupdf.TOOLS.mupdf_display_warnings(False)
    result = read(sys.argv[1], sys.argv[2], int(sys.argv[3]))
    sys.stdout.buffer.write(json.dumps(result).encode("utf-8"))
