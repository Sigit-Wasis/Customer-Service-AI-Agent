from langchain.tools import Tool
from app.rag import get_retriever


def search_kb(query: str) -> str:
    """Cari jawaban dari knowledge base perusahaan (FAQ, kebijakan, panduan produk)."""
    try:
        retriever = get_retriever()
        nodes = retriever.retrieve(query)
        if not nodes:
            return "Tidak ditemukan informasi terkait di dalam knowledge base."
        
        # Gabungkan isi teks (content) dari node yang ditemukan
        context = "\n\n".join([n.node.get_content() for n in nodes])
        return context
    except FileNotFoundError as e:
        return f"Knowledge base belum siap: {e}"
    except Exception as e:
        return f"Terjadi kesalahan saat mencari di knowledge base: {e}"


knowledge_base_tool = Tool(
    name="search_knowledge_base",
    func=search_kb,
    description=(
        "Gunakan untuk mencari jawaban kebijakan, FAQ, prosedur refund/garansi, "
        "atau panduan produk dari knowledge base perusahaan. "
        "Input: pertanyaan dalam bahasa natural."
    ),
)
