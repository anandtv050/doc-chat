import tiktoken

from pipeline.config import CHUNK_OVERLAP, CHUNK_SIZE
from pipeline.schemas import Chunk, Page

encoder = tiktoken.get_encoding("cl100k_base")


def split_pages(pages: list[Page], chunk_size: int = CHUNK_SIZE, overlap: int = CHUNK_OVERLAP) -> list[Chunk]:
    """each page make it into each chunk based on token , also overlap happening."""
    chunks = []
    step = chunk_size - overlap
    for page in pages:
        tokens = encoder.encode(page.text)
        for start in range(0, len(tokens), step):
            piece = tokens[start:start + chunk_size]
            chunks.append(Chunk(
                document_id=page.document_id,
                chunk_index=len(chunks),
                page_number=page.page_number,
                text=encoder.decode(piece),
            ))
            if start + chunk_size >= len(tokens):
                break
    return chunks