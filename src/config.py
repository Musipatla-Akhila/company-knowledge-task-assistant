import os
from dotenv import load_dotenv

load_dotenv()
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "").strip()
CHAT_MODEL = os.getenv("CHAT_MODEL", "gemini-3.5-flash-lite")
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "gemini-embedding-001")
DOCUMENTS_DIR = os.getenv("DOCUMENTS_DIR", "documents")
VECTORSTORE_DIR = os.getenv("VECTORSTORE_DIR", "vectorstore")

def require_api_key():
    if not GOOGLE_API_KEY:
        raise RuntimeError("Missing GOOGLE_API_KEY. Copy .env.example to .env and add your key.")