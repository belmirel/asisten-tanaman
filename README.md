# Asisten Perawatan Tanaman (RAG + MCP)

Tema: Perawatan & Penyiraman Tanaman. Asisten chat yang menjawab kapan tanaman perlu disiram dan bagaimana merawatnya.

## Masalah
Sulit tahu kapan tanaman perlu disiram dan bagaimana merawatnya. Aplikasi ini menggabungkan kondisi sensor terbaru (MCP) dengan panduan perawatan (RAG). Data sensor di sini adalah data dummy.

## Cara kerja
Chat (Streamlit) -> LLM Groq -> memilih tool -> jawaban + bukti sumber.

- `search_docs` (RAG, FAISS): mencari panduan di `docs/panduan_tanaman.md`.
- `cek_sensor` dan `cek_jadwal` (MCP, SQLite): membaca kelembapan, suhu, dan jadwal siram.

## Setup
Butuh Python 3.10 sampai 3.13 (diuji di 3.13) dan API key Groq.

Windows (PowerShell):

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Mac/Linux:

```
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Buka file `.env`, lalu isi `GROQ_API_KEY` dengan key dari console.groq.com.

## Menjalankan
```
streamlit run app.py
```
Buka `localhost:8501`. Model embedding diunduh otomatis saat pencarian dokumen pertama, jadi jawaban pertama bisa lebih lambat.

## Contoh pertanyaan
- Apakah cabai perlu disiram sekarang?
- Bagaimana cara merawat tomat?
- Kapan jadwal menyiram lidah buaya?

## Hasil uji coba
Skenario 1: pertanyaan normal dengan bukti sumber

![Skenario 1](screenshots/skenario1.png)

Skenario 2: informasi tidak tersedia

![Skenario 2](screenshots/skenario2.png)

Skenario 3: pertanyaan di luar topik

![Skenario 3](screenshots/skenario3.png)
