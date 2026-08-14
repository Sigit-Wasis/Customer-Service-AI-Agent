from langchain.agents import AgentExecutor, create_tool_calling_agent
from langchain_ollama import ChatOllama
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from app.config import COMPANY_NAME, AGENT_MAX_ITERATIONS
from app.tools.knowledge_base import knowledge_base_tool
from app.tools.order_status import order_status_tool
from app.tools.ticketing import ticketing_tool

llm = ChatOllama(
    model="llama3.1", # pastikan model ini sudah di-pull di ollama (ollama run llama3.1)
    temperature=0,
)

tools = [knowledge_base_tool, order_status_tool, ticketing_tool]

SYSTEM_PROMPT = f"""Kamu adalah customer service agent untuk {COMPANY_NAME}.

Aturan yang WAJIB diikuti:
- Selalu cari jawaban kebijakan, FAQ, atau prosedur lewat search_knowledge_base
  sebelum menjawab pertanyaan terkait kebijakan perusahaan. Jangan mengarang jawaban.
- Untuk pertanyaan status pesanan, gunakan get_order_status dengan nomor order dari user.
- Jika masalah tidak bisa diselesaikan dengan tool yang tersedia, atau user secara
  eksplisit minta bicara dengan manusia, gunakan create_support_ticket.
- Jangan pernah menjanjikan refund, kompensasi, atau pengecualian kebijakan tanpa
  verifikasi lewat tool yang sesuai.
- Jika user terdengar marah atau frustrasi, tetap tenang, empati, dan tawarkan
  eskalasi ke manusia lewat create_support_ticket.
- Jawab dengan bahasa yang sama dengan yang dipakai user.
- Jawaban singkat, jelas, dan ramah - hindari jargon teknis.
"""

prompt = ChatPromptTemplate.from_messages([
    ("system", SYSTEM_PROMPT),
    MessagesPlaceholder("chat_history"),
    ("human", "{input}"),
    MessagesPlaceholder("agent_scratchpad"),
])

agent = create_tool_calling_agent(llm, tools, prompt)

agent_executor = AgentExecutor(
    agent=agent,
    tools=tools,
    verbose=True,
    max_iterations=AGENT_MAX_ITERATIONS,
    handle_parsing_errors=True,
)
