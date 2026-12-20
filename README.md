# Asisten Perawatan Tanaman (RAG + MCP)

## Masalah

Sulit tahu kapan tanaman perlu disiram dan bagaimana merawatnya. Data sensor di sini adalah data dummy.

## Alur

Chat (Streamlit) -> LLM Groq -> memilih `search\_docs` (RAG, FAISS) dan/atau `cek\_sensor`, `cek\_jadwal` (MCP, SQLite) -> jawaban + bukti sumber.

## Setup (Python 3.10+)

&#x20;   python -m venv .venv
    source .venv/bin/activate     # Windows: .venv\\Scripts\\activate
    pip install -r requirements.txt
    cp .env.example .env          # Windows: copy .env.example .env

Isi `GROQ\_API\_KEY` di `.env`, lalu jalankan `streamlit run app.py`.
Model embedding diunduh otomatis saat pencarian dokumen pertama.

## Skenario demo

1. Normal: "Apakah cabai perlu disiram sekarang?"
2. Tidak tersedia: "Bagaimana kondisi sensor tanaman anggrek?"
3. Di luar topik: "Siapa presiden pertama Indonesia?"



\## Hasil uji coba

Skenario 1: pertanyaan normal dengan bukti sumber

!\[Skenario 1](screenshots/skenario1.png)



Skenario 2: informasi tidak tersedia

!\[Skenario 2](screenshots/skenario2.png)



Skenario 3: pertanyaan di luar topik

!\[Skenario 3](screenshots/skenario3.png)

