from pathlib import Path
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma
from src.config import DOCUMENTS_DIR, VECTORSTORE_DIR, EMBEDDING_MODEL, require_api_key

def load_documents():
    folder = Path(DOCUMENTS_DIR)
    folder.mkdir(parents=True, exist_ok=True)
    docs = []
    for file in sorted(folder.glob("*.txt")):
        content = file.read_text(encoding="utf-8").strip()
        if content:
            docs.append(Document(page_content=content, metadata={"source": file.name}))
    if not docs:
        raise RuntimeError("No .txt policy documents found in the documents folder.")
    return docs

def get_embeddings():
    require_api_key()
    return GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)

def index_documents(force_rebuild=False):
    docs = load_documents()
    splitter = RecursiveCharacterTextSplitter(chunk_size=700, chunk_overlap=100)
    chunks = splitter.split_documents(docs)
    path = Path(VECTORSTORE_DIR)
    path.mkdir(parents=True, exist_ok=True)
    if force_rebuild:
        # Don't delete the folder (Windows keeps chroma.sqlite3 locked); clear the collection instead.
        try:
            Chroma(
                collection_name="company_policies",
                persist_directory=str(path),
                embedding_function=get_embeddings(),
            ).delete_collection()
        except Exception:
            pass
    Chroma.from_documents(
        documents=chunks,
        embedding=get_embeddings(),
        persist_directory=str(path),
        collection_name="company_policies",
    )
    return len(chunks)

def get_vector_store():
    path = Path(VECTORSTORE_DIR)
    if not path.exists() or not any(path.iterdir()):
        index_documents()
    return Chroma(
        collection_name="company_policies",
        persist_directory=str(path),
        embedding_function=get_embeddings(),
    )

def retrieve_context(question, k=4):
    docs = get_vector_store().similarity_search(question, k=k)
    context = "\n\n".join(
        f"[Source: {doc.metadata.get('source', 'unknown')}]\n{doc.page_content}"
        for doc in docs
    )
    sources = sorted({doc.metadata.get("source", "unknown") for doc in docs})
    return context, sources
