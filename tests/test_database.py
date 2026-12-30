
import sqlite3
import numpy as np

from database.db import (
    initialize_database,
    get_document,
    save_document,
    replace_document_chunks,
    get_all_chunks,
    get_chunk_count,
    delete_document_chunks,
)


def test_database_saves_and_retrieves_document(tmp_path, monkeypatch):
    import database.db as db

    monkeypatch.setattr(
        db,
        "DATABASE_PATH",
        tmp_path / "test.db"
    )

    db.initialize_database()

    metadata = {
        "doc_id": "test123",
        "file_name": "Test.pdf",
        "folder_path": "Policies",
        "modified_time": "2026-12-30",
        "content_hash": "abc123",
        "status": "success",
    }

    db.save_document(metadata)

    document = db.get_document("test123")

    assert document["file_name"] == "Test.pdf"
    assert document["status"] == "success"


def test_database_stores_chunks_and_embeddings(tmp_path, monkeypatch):
    import database.db as db

    monkeypatch.setattr(
        db,
        "DATABASE_PATH",
        tmp_path / "test.db"
    )

    db.initialize_database()

    embeddings = np.array([
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6]
    ], dtype="float32")

    chunks = ["First chunk", "Second chunk"]

    metadata = [
        {"file_name": "Test.pdf", "chunk_index": 0},
        {"file_name": "Test.pdf", "chunk_index": 1},
    ]

    db.replace_document_chunks(
        "test123",
        chunks,
        metadata,
        embeddings
    )

    assert db.get_chunk_count("test123") == 2


def test_database_deletes_document_chunks(tmp_path, monkeypatch):
    import database.db as db

    monkeypatch.setattr(
        db,
        "DATABASE_PATH",
        tmp_path / "test.db"
    )

    db.initialize_database()

    embeddings = np.array([[0.1, 0.2]], dtype="float32")

    db.replace_document_chunks(
        "test123",
        ["Test chunk"],
        [{"file_name": "Test.pdf"}],
        embeddings
    )

    db.delete_document_chunks("test123")

    assert db.get_chunk_count("test123") == 0
