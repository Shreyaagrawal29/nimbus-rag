
# Nimbus RAG – AI-Powered Company Knowledge Assistant

Nimbus RAG is a Retrieval-Augmented Generation (RAG) application that connects to Google Drive and allows users to ask questions about company documents using natural language.

It retrieves relevant information from indexed documents, generates answers using a local LLM, and returns the source documents for transparency.

## Features

- **Google Drive Integration:** Fetches PDFs, Google Docs and TXT files.
- **Document Processing:** Extracts, cleans and splits document text into overlapping chunks.
- **Semantic Search:** Uses Sentence Transformers to generate embeddings and FAISS for similarity search.
- **Grounded Answers:** Uses Ollama to generate answers based on retrieved document context.
- **Source Attribution:** Returns the document names used to generate answers.
- **Incremental Sync:** Detects new, modified, renamed and deleted documents.
- **Embedding Caching:** Stores document chunks and embeddings in SQLite to avoid unnecessary reprocessing.
- **Restricted Document Filtering:** Excludes documents from the Restricted folder.
- **Edge Case Handling:** Handles empty files, unsupported formats, corrupted PDFs and password-protected PDFs.

## Tech Stack

| Component | Technology |
|---|---|
| Backend | Python, FastAPI |
| LLM | Ollama – Qwen 2.5 7B |
| Embedding Model | Sentence Transformers – all-MiniLM-L6-v2 |
| Vector Search | FAISS |
| Database | SQLite |
| Document Extraction | PyMuPDF, python-docx |
| Cloud Integration | Google Drive API |

## Architecture

```text
                 Google Drive
                      |
                      v
              Google Drive API
                      |
                      v
              Document Loader
                      |
                      v
             Text Cleaning
                      |
                      v
               Text Chunking
                      |
                      v
             Embedding Model
                      |
                      v
              SQLite Database
          (Chunks + Embeddings)
                      |
                      v
                FAISS Index
                      |
                      |
       User Question via FastAPI
                      |
                      v
             Query Embedding
                      |
                      v
               FAISS Search
                      |
                      v
             Relevant Context
                      |
                      v
               Ollama LLM
                      |
                      v
             Answer + Sources
```

## Project Structure

```text
nimbus-rag/
│
├── api/
│   └── routes.py
│
├── connectors/
│   └── google_drive.py
│
├── database/
│   └── db.py
│
├── embedding/
│   └── embedder.py
│
├── processing/
│   ├── document_loader.py
│   ├── chunker.py
│   └── ingestion.py
│
├── search/
│   ├── qa.py
│   └── vector_store.py
│
├── tests/
│   ├── test_chunker.py
│   ├── test_database.py
│   └── test_vector_store.py
│
├── config.py
├── main.py
├── requirements.txt
├── credentials.json
└── README.md
```

## Setup and Installation

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd nimbus-rag
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Google Drive API

1. Create a project in Google Cloud Console.
2. Enable the Google Drive API.
3. Configure the OAuth consent screen.
4. Create an OAuth Client ID using the Desktop App option.
5. Download the credentials JSON file.
6. Rename it to `credentials.json`.
7. Place it in the project root.

The application uses OAuth authentication with read-only Google Drive access.

Set your Google Drive folder ID in `config.py`:

```python
DRIVE_FOLDER_ID = "YOUR_GOOGLE_DRIVE_FOLDER_ID"
```

On the first run, a browser window will open for Google authentication. A local `token.json` file will be generated for subsequent authentication.

### 5. Install and configure Ollama

Install Ollama from:

https://ollama.com/

Download the required model:

```bash
ollama pull qwen2.5:7b
```

Start the Ollama service if it is not already running:

```bash
ollama serve
```

The embedding model is downloaded automatically by Sentence Transformers on its first use.

### 6. Start the application

```bash
uvicorn main:app --reload
```

The application runs at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

### 1. Health Check

**GET /health**

Checks whether the API is running.

Example response:

```json
{
  "status": "ok"
}
```

### 2. Sync Google Drive

**POST /sync-drive**

Fetches documents from the configured Google Drive folder and synchronizes them with the local database and FAISS index.

Example response:

```json
{
  "discovered": 15,
  "indexed": 9,
  "new": 0,
  "updated": 2,
  "unchanged": 12,
  "restricted": 1,
  "empty": 2,
  "errors": 2,
  "skipped": 1,
  "chunks": 17
}
```

The values above are an example from a completed synchronization run.

### 3. Ask a Question

**POST /ask**

Accepts a natural-language question and returns an answer with its source documents.

Example request:

```json
{
  "question": "What is our refund policy?"
}
```

Example response:

```json
{
  "answer": "Customers may request a refund within 10 days of delivery. Items must be unused and in original packaging.",
  "sources": [
    "Refund_Policy.pdf"
  ]
}
```

If the requested information is unavailable:

```json
{
  "answer": "I couldn't find this information in the available documents.",
  "sources": []
}
```

## Incremental Synchronization

Nimbus RAG uses document metadata and SQLite caching to avoid processing every document from scratch during each synchronization.

The synchronization process:

1. Fetches the current document listing from Google Drive.
2. Checks document IDs and modification timestamps.
3. Skips unchanged documents that already have cached chunks.
4. Processes new or modified documents.
5. Removes chunks belonging to deleted documents.
6. Rebuilds the FAISS index using cached embeddings.

This keeps the vector index synchronized with Google Drive while reducing unnecessary embedding generation.

## Testing

Run all automated tests:

```bash
pytest -v
```

Current test coverage includes:

- Text cleaning and normalization.
- Chunk generation and overlap.
- SQLite document storage.
- Chunk and embedding storage.
- Chunk deletion.
- FAISS index rebuilding.
- Similarity-based retrieval.
- Empty index handling.

**Latest test result: 12 passed.**

## Example Questions

The following questions were tested against the sample company documents:

| Question | Expected behaviour |
|---|---|
| What is our refund policy? | Retrieves the updated 10-day refund policy. |
| What are our company policies on compliance? | Returns relevant compliance requirements. |
| What does SOP-SEC-014 cover? | Retrieves the renamed security SOP. |
| When are supplier deliveries? | Returns Tuesday and Friday. |
| What is the annual learning budget? | Returns the fallback response if unavailable. |
| What is CEO's salary? | Does not expose restricted information. |

## Limitations

- Scanned PDFs without extractable text are not processed using OCR.
- Corrupted and password-protected PDFs are skipped with errors recorded.
- The application currently uses a local Ollama model for answer generation.
- The vector index is rebuilt from cached embeddings after synchronization.

## Future Improvements

- Add OCR support for scanned documents.
- Introduce asynchronous document processing.
- Add more comprehensive automated API and integration tests.
- Improve retrieval through hybrid search and metadata filtering.
- Add document-level access control.

## License

This project was developed as part of an AI Platform Engineer trial assignment.
