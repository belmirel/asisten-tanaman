"""RAG: potong dokumen per judul, embed, cari dengan FAISS."""
from pathlib import Path
import faiss
from sentence_transformers import SentenceTransformer

class Rag:
    def __init__(self, folder=Path(__file__).with_name("docs")):
        self.chunks = []
        for f in folder.glob("*.md"):
            for bagian in f.read_text(encoding="utf-8").split("\n## ")[1:]:
                self.chunks.append((f"{f.name} > {bagian.splitlines()[0]}", bagian.strip()))
        self.model = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
        v = self.model.encode([t for _, t in self.chunks], normalize_embeddings=True)
        self.index = faiss.IndexFlatIP(v.shape[1])
        self.index.add(v)

    def search(self, pertanyaan, k=3):
        q = self.model.encode([pertanyaan], normalize_embeddings=True)
        skor, ids = self.index.search(q, min(k, len(self.chunks)))
        hasil = [f"[Sumber: {self.chunks[i][0]}]\n{self.chunks[i][1]}" for s, i in zip(skor[0], ids[0]) if s > 0.25]
        return "\n\n".join(hasil) or "Tidak ada dokumen yang relevan."
