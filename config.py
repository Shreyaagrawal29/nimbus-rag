
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

# Google Drive
DRIVE_FOLDER_ID = "1-a5KLAe6oLc0lxcFNrpyvli_qVz6EJjm"

# Local storage
STORAGE_DIR = BASE_DIR / "storage"
STORAGE_DIR.mkdir(exist_ok=True)

DATABASE_PATH = STORAGE_DIR / "nimbus.db"
FAISS_INDEX_PATH = STORAGE_DIR / "faiss.index"

# Embedding model
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"

# Retrieval
TOP_K = 5
# LLM configuration
OLLAMA_URL = "http://localhost:11434/api/generate"
CHAT_MODEL = "qwen2.5:7b"

# Retrieval configuration
SIMILARITY_THRESHOLD = 0.35