from sentence_transformers import SentenceTransformer

MODEL_NAME = "BAAI/bge-small-en-v1.5"
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

_model = SentenceTransformer(MODEL_NAME)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Chunks (documents) -> vectors ."""
    return _model.encode(texts, normalize_embeddings=True).tolist()


def embed_query(question: str) -> list[float]:
    """convert user questions into vector format."""
    return _model.encode(QUERY_PREFIX + question, normalize_embeddings=True).tolist()