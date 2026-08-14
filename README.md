# Customer Service AI Agent

AI agent customer service berbasis **LangChain** (orkestrasi agent & tools),
**LlamaIndex + ChromaDB** (RAG untuk knowledge base), dan **FastAPI** (API server).

## Fitur

- Menjawab pertanyaan FAQ/kebijakan lewat RAG dari knowledge base
- Cek status pesanan lewat tool custom
- Buat tiket support otomatis untuk eskalasi ke manusia
- Memori percakapan per sesi
- Siap dijalankan dengan Docker

## Struktur Proyek

```
customer-service-agent/
├── app/
│   ├── main.py              # FastAPI entry point + endpoint /chat
│   ├── agent.py              # LangChain agent, system prompt, tools
│   ├── rag.py                 # LlamaIndex + ChromaDB setup
│   ├── config.py              # Load environment variables
│   └── tools/
│       ├── knowledge_base.py  # Tool: cari jawaban di knowledge base
│       ├── order_status.py    # Tool: cek status pesanan
│       └── ticketing.py       # Tool: buat tiket support
├── data/knowledge_base/       # Dokumen FAQ/kebijakan (isi sesuai kebutuhanmu)
├── requirements.txt
├── Dockerfile
├── docker-compose.yml
└── .env.example
```

## Cara Menjalankan (Lokal, tanpa Docker)

1. Buat virtual environment dan install dependencies:

   ```bash
   python -m venv venv
   source venv/bin/activate    # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Salin `.env.example` menjadi `.env`, lalu isi `ANTHROPIC_API_KEY`:

   ```bash
   cp .env.example .env
   ```

3. Tambahkan dokumen FAQ/kebijakan perusahaanmu ke folder `data/knowledge_base/`
   (format `.md`, `.txt`, atau `.pdf` semua didukung). Sudah ada contoh
   `faq_umum.md` sebagai starter.

4. Jalankan server:

   ```bash
   uvicorn app.main:app --reload
   ```

   Index vector DB akan otomatis dibangun saat pertama kali endpoint dipanggil.

5. Tes lewat curl:

   ```bash
   curl -X POST http://localhost:8000/chat \
     -H "Content-Type: application/json" \
     -d '{"session_id": "user-123", "message": "Berapa lama proses refund?"}'
   ```

   Atau buka dokumentasi interaktif di `http://localhost:8000/docs`.

## Cara Menjalankan dengan Docker

```bash
cp .env.example .env   # isi ANTHROPIC_API_KEY dulu
docker compose up --build
```

Server akan berjalan di `http://localhost:8000`.

## Menambah / Mengubah Knowledge Base

1. Tambah/edit file di `data/knowledge_base/`.
2. Hapus folder `chroma_db/` (atau panggil `reindex()` dari `app/rag.py`) agar
   index dibangun ulang dengan dokumen terbaru.

## Menghubungkan ke Sistem Nyata

Ganti implementasi placeholder berikut dengan integrasi API sungguhan:

- `app/tools/order_status.py` — arahkan `ORDER_API_BASE_URL` di `.env` ke API
  order management kamu.
- `app/tools/ticketing.py` — ganti `create_ticket()` dengan panggilan API ke
  Zendesk/Freshdesk/Intercom/dll.

## Rekomendasi untuk Produksi

- **Memori sesi**: ganti dict in-memory di `main.py` dengan Redis agar tidak
  hilang saat restart dan bisa discale ke banyak instance.
- **Vector DB**: Chroma cocok untuk pengembangan; untuk skala besar
  pertimbangkan Pinecone, Qdrant, atau pgvector.
- **Autentikasi & rate limiting**: tambahkan middleware FastAPI (API key/JWT)
  sebelum expose endpoint ke publik.
- **Streaming response**: gunakan `agent_executor.stream()` bersama
  `StreamingResponse` FastAPI kalau butuh jawaban streaming ke frontend.
- **Monitoring**: log setiap tool call dan kegagalan agent untuk audit dan
  quality control.
