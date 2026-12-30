import hashlib

from connectors.google_drive import get_project_files
from processing.document_loader import load_document
from processing.chunker import chunk_text
from embedding.embedder import get_embedder
from search.vector_store import VectorStore

from database.db import (
    initialize_database,
    get_document,
    get_chunk_count,
    replace_document_chunks,
    get_all_chunks,
    save_document,
    delete_missing_documents,
    log_sync,
)


def sync_documents():
    initialize_database()

    files = get_project_files()
    embedder = get_embedder()

    active_ids = []

    stats = {
        "discovered": len(files),
        "indexed": 0,
        "new": 0,
        "updated": 0,
        "unchanged": 0,
        "restricted": 0,
        "empty": 0,
        "errors": 0,
        "skipped": 0,
        "chunks": 0,
    }

    for file in files:
        file_id = file["id"]
        file_name = file["name"]
        folder_path = file.get("folder_path", "")
        modified_time = file.get("modifiedTime")

        # Exclude restricted documents.
        if folder_path.split("/")[0].lower() == "restricted":
            stats["restricted"] += 1
            continue

        active_ids.append(file_id)

        # Check whether this document is already stored.
        previous = get_document(file_id)
        cached_chunks = get_chunk_count(file_id)

        if (
            previous
            and previous["modified_time"] == modified_time
            and (
                previous["status"] != "success"
                or cached_chunks > 0
            )
        ):
            stats["unchanged"] += 1

            if previous["status"] == "success":
                stats["indexed"] += 1
                stats["chunks"] += cached_chunks
            elif previous["status"] == "empty":
                stats["empty"] += 1
            elif previous["status"] == "error":
                stats["errors"] += 1
            else:
                stats["skipped"] += 1

            continue

        # Process new or modified documents.
        result = load_document(file)
        text = result["text"]

        content_hash = (
            hashlib.sha256(text.encode("utf-8")).hexdigest()
            if text else ""
        )

        document_record = {
            "doc_id": file_id,
            "file_name": file_name,
            "folder_path": folder_path,
            "modified_time": modified_time,
            "content_hash": content_hash,
            "status": result["status"],
        }

        # Remove old chunks before storing updated content.
        chunks = []

        if result["status"] == "success":
            chunks = chunk_text(text)

        embeddings = (
            embedder.generate_embeddings(chunks)
            if chunks else []
        )

        metadata = [
            {
                "doc_id": file_id,
                "file_name": file_name,
                "folder_path": folder_path,
                "source": "gdrive",
                "chunk_index": index,
                "modified_time": modified_time,
            }
            for index in range(len(chunks))
        ]

        replace_document_chunks(
            file_id,
            chunks,
            metadata,
            embeddings
        )

        save_document(document_record)

        if result["status"] == "success":
            stats["indexed"] += 1
            stats["chunks"] += len(chunks)
        elif result["status"] == "empty":
            stats["empty"] += 1
        elif result["status"] == "error":
            stats["errors"] += 1
        else:
            stats["skipped"] += 1

        if previous:
            stats["updated"] += 1
            action = "updated"
        else:
            stats["new"] += 1
            action = "new"

        log_sync(
            file_name,
            action,
            result["error"] or "Document processed"
        )

    # Remove documents that no longer exist in Drive.
    delete_missing_documents(active_ids)

    # Rebuild FAISS from cached embeddings.
    vector_store = VectorStore()
    vector_store.rebuild(get_all_chunks())
    vector_store.save()

    return stats
