
import numpy as np

from search.vector_store import VectorStore


def test_vector_store_rebuilds_index():
    store = VectorStore()

    embeddings = [
        np.array([1.0, 0.0, 0.0], dtype="float32"),
        np.array([0.0, 1.0, 0.0], dtype="float32"),
    ]

    rows = [
        {
            "chunk_text": "First document",
            "metadata": '{"file_name": "First.pdf"}',
            "embedding": embeddings[0].tobytes(),
        },
        {
            "chunk_text": "Second document",
            "metadata": '{"file_name": "Second.pdf"}',
            "embedding": embeddings[1].tobytes(),
        },
    ]

    store.rebuild(rows)

    assert store.index.ntotal == 2


def test_vector_store_returns_most_similar_result():
    store = VectorStore()

    embeddings = [
        np.array([1.0, 0.0, 0.0], dtype="float32"),
        np.array([0.0, 1.0, 0.0], dtype="float32"),
    ]

    rows = [
        {
            "chunk_text": "First document",
            "metadata": '{"file_name": "First.pdf"}',
            "embedding": embeddings[0].tobytes(),
        },
        {
            "chunk_text": "Second document",
            "metadata": '{"file_name": "Second.pdf"}',
            "embedding": embeddings[1].tobytes(),
        },
    ]

    store.rebuild(rows)

    results = store.search(
        np.array([1.0, 0.0, 0.0], dtype="float32"),
        top_k=2
    )

    assert results[0]["file_name"] == "First.pdf"
    assert results[0]["score"] > results[1]["score"]


def test_vector_store_returns_empty_for_no_index():
    store = VectorStore()

    results = store.search(
        np.array([1.0, 0.0, 0.0], dtype="float32")
    )

    assert results == []
