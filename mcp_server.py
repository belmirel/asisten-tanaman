"""MCP server: membaca kondisi sensor dan jadwal penyiraman dari SQLite."""
import sqlite3
from pathlib import Path
from mcp.server.fastmcp import FastMCP

DB = Path(__file__).with_name("tanaman.db")
mcp = FastMCP("tanaman")

def init_db():
    with sqlite3.connect(DB) as c:
        c.execute("CREATE TABLE IF NOT EXISTS tanaman(nama TEXT PRIMARY KEY, kelembapan_tanah INT, suhu REAL, waktu_baca TEXT, jadwal TEXT)")
        c.executemany("INSERT OR IGNORE INTO tanaman VALUES(?,?,?,?,?)", [
            ("cabai", 45, 31.0, "2026-12-10 07:00", "setiap hari 07:00 dan 16:00"),
            ("tomat", 72, 29.5, "2026-12-10 07:00", "setiap hari 07:00"),
            ("lidah buaya", 30, 30.0, "2026-12-10 07:00", "seminggu sekali, Senin 07:00"),
        ])

def query(nama: str, kolom: str) -> str:
    try:
        with sqlite3.connect(DB) as c:
            row = c.execute(f"SELECT {kolom} FROM tanaman WHERE nama=?", (nama.strip().lower(),)).fetchone()
            if row is None:
                ada = ", ".join(r[0] for r in c.execute("SELECT nama FROM tanaman"))
                return f"Data '{nama}' tidak ditemukan. Tanaman yang tercatat: {ada}."
        return str(dict(zip(kolom.split(","), row)))
    except sqlite3.Error:
        return "Sumber data sensor tidak tersedia."

@mcp.tool()
def cek_sensor(nama: str) -> str:
    """Kelembapan tanah (%), suhu (C), dan waktu pembacaan terakhir sebuah tanaman."""
    return query(nama, "kelembapan_tanah,suhu,waktu_baca")

@mcp.tool()
def cek_jadwal(nama: str) -> str:
    """Jadwal penyiraman sebuah tanaman."""
    return query(nama, "jadwal")

if __name__ == "__main__":
    init_db()
    mcp.run()
