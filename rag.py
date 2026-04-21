"""
rag.py – RAG pipeline for loading, chunking, embedding, and retrieving
information from the AutoStream knowledge base (knowledge.md).
"""

from __future__ import annotations

import os
from pathlib import Path

from langchain_community.document_loaders import UnstructuredMarkdownLoader
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

# ──────────────────────────── Configuration ──────────────────────────────────

KNOWLEDGE_PATH = Path(__file__).parent / "knowledge.md"
EMBEDDING_MODEL = "models/gemini-embedding-001"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 100


# ───────────────────────── Build Vector Store ────────────────────────────────

def _build_vector_store() -> InMemoryVectorStore:
    """Load knowledge.md, split into chunks, and return an in-memory vector store."""

    # 1. Load the markdown document
    loader = UnstructuredMarkdownLoader(str(KNOWLEDGE_PATH))
    documents = loader.load()

    # 2. Split into manageable chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        separators=["\n---\n", "\n## ", "\n### ", "\n\n", "\n", " "],
    )
    chunks = splitter.split_documents(documents)

    # 3. Create embeddings and vector store
    embeddings = GoogleGenerativeAIEmbeddings(model=EMBEDDING_MODEL)
    vector_store = InMemoryVectorStore.from_documents(chunks, embeddings)

    return vector_store


# Singleton – initialised once on import
_vector_store: InMemoryVectorStore | None = None


def get_vector_store() -> InMemoryVectorStore:
    """Return the singleton vector store, building it on first call."""
    global _vector_store
    if _vector_store is None:
        _vector_store = _build_vector_store()
    return _vector_store


def retrieve(query: str, k: int = 3) -> str:
    """Retrieve the top-k most relevant chunks for a query and return as a single string."""
    store = get_vector_store()
    docs = store.similarity_search(query, k=k)
    return "\n\n---\n\n".join(doc.page_content for doc in docs)
