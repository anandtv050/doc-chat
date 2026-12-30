import pymupdf  # PyMuPDF

from pipeline.schemas import Page


def load_pdf(path: str, document_id: str) -> list[Page]:
    """read each page and return page wise  (from page numbers1 )."""
    pages = []
    with pymupdf.open(path) as pdf:
        for index, pdf_page in enumerate(pdf):
            text = pdf_page.get_text("text").strip()
            pages.append(Page(document_id=document_id, page_number=index + 1, text=text))
    return pages