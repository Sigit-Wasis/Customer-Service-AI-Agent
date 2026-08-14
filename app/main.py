from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
from langchain_core.messages import HumanMessage, AIMessage

from app.agent import agent_executor
from app.config import MAX_CHAT_HISTORY

app = FastAPI(
    title="Customer Service AI Agent",
    description="AI agent customer service berbasis LangChain + LlamaIndex + FastAPI",
    version="1.0.0",
)

# Sesuaikan origin ini dengan domain frontend kamu di produksi
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Memori percakapan sederhana per sesi, disimpan di memory server.
# Untuk produksi, ganti dengan Redis/database agar tidak hilang saat restart
# dan bisa discale ke banyak instance.
session_memory: dict[str, list] = {}


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ChatResponse(BaseModel):
    reply: str
    session_id: str


@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    if not req.message.strip():
        raise HTTPException(status_code=400, detail="Pesan tidak boleh kosong.")

    history = session_memory.get(req.session_id, [])

    try:
        result = agent_executor.invoke({
            "input": req.message,
            "chat_history": history,
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Agent gagal memproses pesan: {e}")

    output = result["output"]

    history.append(HumanMessage(content=req.message))
    history.append(AIMessage(content=output))
    session_memory[req.session_id] = history[-MAX_CHAT_HISTORY:]

    return ChatResponse(reply=output, session_id=req.session_id)


@app.delete("/chat/{session_id}")
async def clear_session(session_id: str):
    session_memory.pop(session_id, None)
    return {"status": "cleared", "session_id": session_id}


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/", include_in_schema=False)
async def root():
    return RedirectResponse(url="/docs")


@app.get("/swagger/index.html", include_in_schema=False)
async def swagger_ui_redirect():
    return RedirectResponse(url="/docs")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
