from pydantic import BaseModel


class Page(BaseModel):
    document_id: str
    page_number: int   # start from 1 
    text: str


class Chunk(BaseModel):
    document_id: str
    chunk_index: int
    page_number: int
    text: str