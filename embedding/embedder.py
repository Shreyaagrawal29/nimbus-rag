
from sentence_transformers import SentenceTransformer

from config import EMBEDDING_MODEL


class Embedder:

    def __init__(self):
        self.model = SentenceTransformer(EMBEDDING_MODEL)

    def generate_embeddings(self, texts):
        """Generate normalized vector embeddings for text."""

        if not texts:
            return []

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        return embeddings


_embedder = None


def get_embedder():
    global _embedder

    if _embedder is None:
        _embedder = Embedder()

    return _embedder
