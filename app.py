"""UI chat. LLM memilih tool: search_docs (RAG) atau tool MCP."""
import asyncio, json, os, sys
from pathlib import Path
import streamlit as st
from dotenv import load_dotenv
from groq import Groq
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from rag import Rag

load_dotenv()
MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-20b")
SYSTEM = """Kamu asisten perawatan tanaman. Aturan:
- Hanya jawab soal perawatan dan penyiraman tanaman. Di luar itu, tolak dengan sopan tanpa memanggil tool.
- Untuk kondisi sensor atau jadwal, pakai tool cek_sensor / cek_jadwal. Untuk panduan perawatan, pakai search_docs.
- Jawab hanya berdasarkan hasil tool. Jika tidak ada, katakan informasinya tidak tersedia; jangan mengarang.
- Sebutkan sumber (nama dokumen > bagian, atau nama tool). Jawab dalam bahasa Indonesia."""
SEARCH = {"type": "function", "function": {"name": "search_docs", "description": "Cari panduan perawatan tanaman di dokumen.",
          "parameters": {"type": "object", "properties": {"query": {"type": "string"}}, "required": ["query"]}}}

@st.cache_resource
def get_rag():
    return Rag()

async def jawab(riwayat):
    server = StdioServerParameters(command=sys.executable, args=[str(Path(__file__).with_name("mcp_server.py"))])
    async with stdio_client(server) as (r, w), ClientSession(r, w) as sesi:
        await sesi.initialize()
        tools = [SEARCH] + [{"type": "function", "function": {"name": t.name, "description": t.description, "parameters": t.inputSchema}}
                            for t in (await sesi.list_tools()).tools]
        client, bukti = Groq(), []
        pesan = [{"role": "system", "content": SYSTEM}] + riwayat
        for _ in range(5):
            m = client.chat.completions.create(model=MODEL, messages=pesan, tools=tools, temperature=0.2).choices[0].message
            if not m.tool_calls:
                return m.content, bukti
            pesan.append({"role": "assistant", "content": m.content or "", "tool_calls": [t.model_dump() for t in m.tool_calls]})
            for t in m.tool_calls:
                args = json.loads(t.function.arguments or "{}")
                if t.function.name == "search_docs":
                    hasil = get_rag().search(args.get("query", ""))
                else:
                    res = await sesi.call_tool(t.function.name, args)
                    hasil = "\n".join(c.text for c in res.content if c.type == "text")
                bukti.append((t.function.name, args, hasil))
                pesan.append({"role": "tool", "tool_call_id": t.id, "content": hasil})
        return "Pertanyaan belum bisa diselesaikan. Coba tulis lebih spesifik.", bukti

def tampil_bukti(bukti):
    if bukti:
        with st.expander("Bukti sumber"):
            for nama, args, hasil in bukti:
                st.markdown(f"**{nama}** `{args}`")
                st.text(hasil)

st.title("🌱 Asisten Perawatan Tanaman")
st.caption("Tanyakan kondisi, jadwal siram, atau cara merawat cabai, tomat, dan lidah buaya.")
st.session_state.setdefault("chat", [])
for c in st.session_state.chat:
    with st.chat_message(c["role"]):
        st.markdown(c["content"])
        tampil_bukti(c.get("bukti"))

if q := st.chat_input("Contoh: Apakah cabai perlu disiram?", max_chars=500):
    if not q.strip():
        st.stop()
    st.chat_message("user").markdown(q)
    st.session_state.chat.append({"role": "user", "content": q})
    with st.chat_message("assistant"):
        try:
            with st.spinner("Memeriksa data..."):
                teks, bukti = asyncio.run(jawab([{"role": c["role"], "content": c["content"]} for c in st.session_state.chat[-6:]]))
        except Exception as e:
            teks, bukti = f"Gagal memproses. Cek GROQ_API_KEY dan koneksi internet. ({type(e).__name__})", []
        st.markdown(teks)
        tampil_bukti(bukti)
    st.session_state.chat.append({"role": "assistant", "content": teks, "bukti": bukti})
