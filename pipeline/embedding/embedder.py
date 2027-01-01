"""Turns text into vectors with bge-small (384 dimensions), run by ONNX Runtime: no torch."""
from fastembed import TextEmbedding

MODEL_NAME = "BAAI/bge-small-en-v1.5"
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
BATCH_SIZE = 16  # more at once costs memory, and the server has little

# One thread: a small server has a fraction of one core, and each extra thread takes memory.
_model = TextEmbedding(MODEL_NAME, threads=1)


def embed_texts(texts: list[str]) -> list[list[float]]:
    """Chunks (documents) -> normalized vectors."""
    return [vector.tolist() for vector in _model.embed(texts, batch_size=BATCH_SIZE)]


def embed_query(question: str) -> list[float]:
    """A user's question -> normalized vector."""
    return embed_texts([QUERY_PREFIX + question])[0]
