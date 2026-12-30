import faiss
import numpy as np

from config import FAISS_INDEX_PATH


class VectorStore:
    def __init__(self):
        self.index = None
        self.metadata = []

    def rebuild(self, rows):
        """Rebuild FAISS from cached SQLite chunks and embeddings."""
        self.index = None
        self.metadata = []

        if not rows:
            return

        vectors = []
        for row in rows:
            embedding = np.frombuffer(
                row["embedding"],
                dtype="float32"
            ).copy()

            vectors.append(embedding)
            self.metadata.append({
                "chunk_text": row["chunk_text"],
                **__import__("json").loads(row["metadata"])
            })

        vectors = np.asarray(vectors, dtype="float32")

        self.index = faiss.IndexFlatIP(vectors.shape[1])
        self.index.add(vectors)

    def save(self):
        """Save the rebuilt FAISS index."""
        if self.index is not None and self.index.ntotal > 0:
            faiss.write_index(self.index, str(FAISS_INDEX_PATH))
        elif FAISS_INDEX_PATH.exists():
            FAISS_INDEX_PATH.unlink()

    def load(self):
        """Load the saved FAISS index."""
        if FAISS_INDEX_PATH.exists():
            self.index = faiss.read_index(str(FAISS_INDEX_PATH))

            # Metadata is restored from the same SQLite chunk records
            # during ingestion. For normal QA, use the metadata cache.
            from database.db import get_all_chunks
            import json

            rows = get_all_chunks()
            self.metadata = [
                {
                    "chunk_text": row["chunk_text"],
                    **json.loads(row["metadata"])
                }
                for row in rows
            ]

    def search(self, query_embedding, top_k=5):
        """Find the most relevant document chunks."""
        if self.index is None or self.index.ntotal == 0:
            return []

        query = np.asarray(
            query_embedding,
            dtype="float32"
        ).reshape(1, -1)

        scores, indices = self.index.search(
            query,
            min(top_k, self.index.ntotal)
        )

        results = []

        for score, idx in zip(scores[0], indices[0]):
            if idx == -1:
                continue

            results.append({
                **self.metadata[idx],
                "score": float(score)
            })

        return results
