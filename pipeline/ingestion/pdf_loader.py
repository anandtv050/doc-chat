import numpy as np
import pymupdf  # PyMuPDF

from pipeline.schemas import Page

MIN_FONT_SIZE = 1.0       # points; smaller cannot be read
MIN_CONTRAST = 20         # 0-255 grey levels between the lightest and darkest pixel where text is
RENDER_SCALE = 1.5
MAX_RENDER_SIDE = 3000    # pixels, so a huge page cannot use up memory


def _is_visible(span: dict, pixels: np.ndarray, scale: float) -> bool:
    """Judged from the rendered page: text nobody can see leaves no contrast where it sits.
    That covers white on white, transparent and unrendered text, whatever the trick, while
    white text on a dark band stays."""
    if span["size"] < MIN_FONT_SIZE:
        return False
    x0, y0, x1, y1 = (int(round(v * scale)) for v in span["bbox"])
    area = pixels[max(y0, 0):max(y1, 0), max(x0, 0):max(x1, 0)]
    return area.size > 0 and int(area.max()) - int(area.min()) >= MIN_CONTRAST


def page_text(page) -> tuple[str, int]:
    """(the page's visible text, how many characters of hidden text were left out)."""
    page.set_rotation(0)  # so text positions and the rendering use the same coordinates
    scale = min(RENDER_SCALE, MAX_RENDER_SIDE / max(page.rect.width, page.rect.height, 1))
    image = page.get_pixmap(matrix=pymupdf.Matrix(scale, scale), colorspace=pymupdf.csGRAY, alpha=False)
    pixels = np.frombuffer(image.samples, np.uint8).reshape(image.height, image.stride)

    lines, hidden = [], 0
    for block in page.get_text("dict")["blocks"]:
        for line in block.get("lines", []):
            kept = []
            for span in line["spans"]:
                if not span["text"].strip() or _is_visible(span, pixels, scale):
                    kept.append(span["text"])
                else:
                    hidden += len(span["text"])
            lines.append("".join(kept))
    if not hidden:
        return page.get_text("text").strip(), 0
    return "\n".join(lines).strip(), hidden


def load_pdf(path: str, document_id: str) -> list[Page]:
    """read each page and return page wise  (from page numbers1 )."""
    pages = []
    with pymupdf.open(path) as pdf:
        for index, pdf_page in enumerate(pdf):
            text, hidden = page_text(pdf_page)
            pages.append(Page(document_id=document_id, page_number=index + 1, text=text, hidden_chars=hidden))
    return pages
