import sqlite3
import json

from config import DATABASE_PATH


def get_connection():
    connection = sqlite3.connect(DATABASE_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def initialize_database():
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS documents (
                doc_id TEXT PRIMARY KEY,
                file_name TEXT NOT NULL,
                folder_path TEXT,
                modified_time TEXT,
                content_hash TEXT,
                status TEXT,
                last_synced TEXT
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS sync_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                file_name TEXT,
                action TEXT,
                details TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        connection.execute("""
            CREATE TABLE IF NOT EXISTS document_chunks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                doc_id TEXT NOT NULL,
                chunk_text TEXT NOT NULL,
                metadata TEXT NOT NULL,
                embedding BLOB NOT NULL
            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS idx_chunks_doc_id
            ON document_chunks(doc_id)
        """)


def get_document(doc_id):
    with get_connection() as connection:
        return connection.execute(
            "SELECT * FROM documents WHERE doc_id = ?",
            (doc_id,)
        ).fetchone()


def save_document(metadata):
    with get_connection() as connection:
        connection.execute("""
            INSERT OR REPLACE INTO documents
            (doc_id, file_name, folder_path, modified_time,
             content_hash, status, last_synced)
            VALUES (?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            metadata["doc_id"],
            metadata["file_name"],
            metadata["folder_path"],
            metadata["modified_time"],
            metadata["content_hash"],
            metadata["status"]
        ))


def replace_document_chunks(doc_id, chunks, metadata, embeddings):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM document_chunks WHERE doc_id = ?",
            (doc_id,)
        )

        for chunk, info, embedding in zip(chunks, metadata, embeddings):
            connection.execute("""
                INSERT INTO document_chunks
                (doc_id, chunk_text, metadata, embedding)
                VALUES (?, ?, ?, ?)
            """, (
                doc_id,
                chunk,
                json.dumps(info),
                embedding.tobytes()
            ))


def get_all_chunks():
    with get_connection() as connection:
        return connection.execute("""
            SELECT chunk_text, metadata, embedding
            FROM document_chunks
            ORDER BY id
        """).fetchall()


def delete_missing_documents(active_ids):
    with get_connection() as connection:
        if active_ids:
            placeholders = ",".join("?" for _ in active_ids)

            connection.execute(
                f"DELETE FROM document_chunks WHERE doc_id NOT IN ({placeholders})",
                active_ids
            )

            connection.execute(
                f"DELETE FROM documents WHERE doc_id NOT IN ({placeholders})",
                active_ids
            )
        else:
            connection.execute("DELETE FROM document_chunks")
            connection.execute("DELETE FROM documents")


def log_sync(file_name, action, details=""):
    with get_connection() as connection:
        connection.execute("""
            INSERT INTO sync_logs (file_name, action, details)
            VALUES (?, ?, ?)
        """, (file_name, action, details))

def get_chunk_count(doc_id):
    with get_connection() as connection:
        result = connection.execute(
            "SELECT COUNT(*) FROM document_chunks WHERE doc_id = ?",
            (doc_id,)
        ).fetchone()
        return result[0]


def delete_document_chunks(doc_id):
    with get_connection() as connection:
        connection.execute(
            "DELETE FROM document_chunks WHERE doc_id = ?",
            (doc_id,)
        )