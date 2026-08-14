import os
from dotenv import load_dotenv

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
COMPANY_NAME = os.getenv("COMPANY_NAME", "Perusahaan Anda")
CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH", "./chroma_db")
KNOWLEDGE_BASE_DIR = os.getenv("KNOWLEDGE_BASE_DIR", "data/knowledge_base")
ORDER_API_BASE_URL = os.getenv("ORDER_API_BASE_URL", "https://internal-api.company.com")
MAX_CHAT_HISTORY = int(os.getenv("MAX_CHAT_HISTORY", "20"))
AGENT_MAX_ITERATIONS = int(os.getenv("AGENT_MAX_ITERATIONS", "5"))

if not ANTHROPIC_API_KEY:
    print("[WARNING] ANTHROPIC_API_KEY belum diset. Isi file .env sebelum menjalankan server.")
