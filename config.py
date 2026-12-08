from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
DATA_DIR = BASE_DIR / "data"
VECTOR_STORE_DIR = DATA_DIR / "vector_store"
SAMPLE_DOCUMENT_DIR = BASE_DIR / "sample_documents"

for directory in (OUTPUT_DIR, DATA_DIR, VECTOR_STORE_DIR, SAMPLE_DOCUMENT_DIR):
    directory.mkdir(parents=True, exist_ok=True)

OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.2")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")
TESSERACT_CMD = os.getenv("TESSERACT_CMD")
MODEL_CACHE_DIR = Path(os.getenv("MODEL_CACHE_DIR", str(DATA_DIR / "models"))).resolve()
EMBEDDING_CACHE_DIR = MODEL_CACHE_DIR / "embeddings"
HANDWRITING_MODEL = os.getenv(
    "HANDWRITING_MODEL", "microsoft/trocr-small-handwritten"
)

for directory in (MODEL_CACHE_DIR, EMBEDDING_CACHE_DIR):
    directory.mkdir(parents=True, exist_ok=True)
