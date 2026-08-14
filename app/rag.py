"""
Modul RAG (Retrieval-Augmented Generation).
Menggunakan LlamaIndex untuk indexing dokumen knowledge base dan
ChromaDB sebagai vector store lokal.

Untuk produksi, ganti ChromaVectorStore dengan Pinecone/Qdrant/pgvector
sesuai kebutuhan skala.
"""

import os
import chromadb
from llama_index.core import (
    VectorStoreIndex,
    SimpleDirectoryReader,
    StorageContext,
    Settings,
)
from llama_index.vector_stores.chroma import ChromaVectorStore
from llama_index.embeddings.huggingface import HuggingFaceEmbedding

from app.config import CHROMA_DB_PATH, KNOWLEDGE_BASE_DIR

# Embedding model open-source (gratis, jalan lokal) - bisa diganti OpenAIEmbedding
# atau embedding model lain sesuai kebutuhan.
# Matikkan LLM default (OpenAI) karena kita hanya butuh LlamaIndex sebagai Retriever
Settings.llm = None
Settings.embed_model = HuggingFaceEmbedding(model_name="BAAI/bge-small-en-v1.5")

_retriever = None


def build_or_load_index() -> VectorStoreIndex:
    """Bangun index baru jika collection kosong, atau load index yang sudah ada."""
    chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    chroma_collection = chroma_client.get_or_create_collection("customer_service_kb")
    vector_store = ChromaVectorStore(chroma_collection=chroma_collection)
    storage_context = StorageContext.from_defaults(vector_store=vector_store)

    if chroma_collection.count() == 0:
        if not os.path.isdir(KNOWLEDGE_BASE_DIR) or not os.listdir(KNOWLEDGE_BASE_DIR):
            raise FileNotFoundError(
                f"Folder knowledge base '{KNOWLEDGE_BASE_DIR}' kosong atau tidak ditemukan. "
                "Tambahkan dokumen FAQ/kebijakan sebelum menjalankan server."
            )
        print(f"[INFO] Membangun index baru dari '{KNOWLEDGE_BASE_DIR}'...")
        documents = SimpleDirectoryReader(KNOWLEDGE_BASE_DIR).load_data()
        index = VectorStoreIndex.from_documents(documents, storage_context=storage_context)
        print(f"[INFO] Index selesai dibangun ({len(documents)} dokumen).")
    else:
        print("[INFO] Memuat index yang sudah ada dari ChromaDB...")
        index = VectorStoreIndex.from_vector_store(vector_store)

    return index


def get_retriever(similarity_top_k: int = 3):
    """Ambil retriever (singleton, dibangun sekali saat pertama dipanggil)."""
    global _retriever
    if _retriever is None:
        index = build_or_load_index()
        _retriever = index.as_retriever(similarity_top_k=similarity_top_k)
    return _retriever


def reindex():
    """Paksa membangun ulang index dari awal (dipanggil manual saat dokumen berubah)."""
    global _retriever
    chroma_client = chromadb.PersistentClient(path=CHROMA_DB_PATH)
    chroma_client.delete_collection("customer_service_kb")
    _retriever = None
    return get_retriever()
