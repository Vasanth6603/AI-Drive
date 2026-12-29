"""Local API for the AI Drive prototype."""

import csv
import io
import os
import uuid
from pathlib import Path

from dotenv import load_dotenv
import psycopg
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from psycopg.rows import dict_row

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+psycopg://ai_drive:change-me-for-local-development@localhost:5432/ai_drive",
).replace("postgresql+psycopg://", "postgresql://")
STORAGE_ROOT = Path(os.getenv("STORAGE_ROOT", "./data/files")).resolve()
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", "10485760"))
SUPPORTED = {".docx", ".txt", ".pdf", ".xlsx", ".csv"}

app = FastAPI(
    title="AI Drive Assistant API",
    version="0.2.0",
    description="Local file storage and search API for the AI Drive prototype.",
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def connect():
    return psycopg.connect(DATABASE_URL, row_factory=dict_row)


def extract_text(filename: str, data: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix == ".txt":
        return data.decode("utf-8", errors="replace")
    if suffix == ".csv":
        rows = csv.reader(io.StringIO(data.decode("utf-8-sig", errors="replace")))
        return "\n".join(", ".join(cell for cell in row) for row in rows)
    if suffix == ".pdf":
        from pypdf import PdfReader

        return "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages)
    if suffix == ".docx":
        from docx import Document

        document = Document(io.BytesIO(data))
        return "\n".join(p.text for p in document.paragraphs)
    if suffix == ".xlsx":
        from openpyxl import load_workbook

        workbook = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        return "\n".join(", ".join(str(v) for v in row if v is not None) for sheet in workbook for row in sheet.iter_rows(values_only=True))
    raise HTTPException(status_code=415, detail="Supported formats: DOCX, TXT, PDF, XLSX, CSV")


@app.on_event("startup")
def initialize_database() -> None:
    STORAGE_ROOT.mkdir(parents=True, exist_ok=True)
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS drive_files (
                id UUID PRIMARY KEY,
                name TEXT NOT NULL,
                content_type TEXT,
                size_bytes BIGINT NOT NULL,
                stored_name TEXT NOT NULL,
                extracted_text TEXT NOT NULL DEFAULT '',
                created_at TIMESTAMPTZ NOT NULL DEFAULT now()
            )
        """)


@app.get("/health", tags=["operations"])
def health() -> dict[str, str]:
    try:
        with connect() as db:
            db.execute("SELECT 1")
        return {"status": "ok", "database": "connected"}
    except psycopg.Error as exc:
        raise HTTPException(status_code=503, detail="Database connection failed") from exc


@app.get("/api/files", tags=["files"])
def list_files() -> list[dict]:
    with connect() as db:
        return db.execute("SELECT id, name, content_type, size_bytes, created_at FROM drive_files ORDER BY created_at DESC").fetchall()


@app.post("/api/files", status_code=201, tags=["files"])
async def upload_file(file: UploadFile = File(...)) -> dict:
    name = Path(file.filename or "").name
    if not name or Path(name).suffix.lower() not in SUPPORTED:
        raise HTTPException(status_code=415, detail="Supported formats: DOCX, TXT, PDF, XLSX, CSV")
    data = await file.read(MAX_UPLOAD_BYTES + 1)
    if len(data) > MAX_UPLOAD_BYTES:
        raise HTTPException(status_code=413, detail=f"File exceeds the {MAX_UPLOAD_BYTES // (1024 * 1024)} MiB limit")
    try:
        text = extract_text(name, data)
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=422, detail="Could not read this file. Check that it is a valid supported document.") from exc
    file_id = uuid.uuid4()
    stored_name = str(file_id) + Path(name).suffix.lower()
    (STORAGE_ROOT / stored_name).write_bytes(data)
    try:
        with connect() as db:
            record = db.execute(
                "INSERT INTO drive_files (id,name,content_type,size_bytes,stored_name,extracted_text) VALUES (%s,%s,%s,%s,%s,%s) RETURNING id,name,content_type,size_bytes,created_at",
                (file_id, name, file.content_type, len(data), stored_name, text),
            ).fetchone()
    except Exception:
        (STORAGE_ROOT / stored_name).unlink(missing_ok=True)
        raise
    return record


@app.get("/api/search", tags=["search"])
def search_files(q: str = "") -> list[dict]:
    query = q.strip()
    if not query:
        return []
    with connect() as db:
        return db.execute(
            "SELECT id,name,content_type,size_bytes,created_at FROM drive_files WHERE name ILIKE %s OR extracted_text ILIKE %s ORDER BY created_at DESC LIMIT 100",
            (f"%{query}%", f"%{query}%"),
        ).fetchall()


@app.get("/api/files/{file_id}/download", tags=["files"])
def download_file(file_id: uuid.UUID):
    from fastapi.responses import FileResponse

    with connect() as db:
        record = db.execute("SELECT name,content_type,stored_name FROM drive_files WHERE id=%s", (file_id,)).fetchone()
    if not record:
        raise HTTPException(status_code=404, detail="File not found")
    path = STORAGE_ROOT / record["stored_name"]
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Stored file is missing")
    return FileResponse(path, filename=record["name"], media_type=record["content_type"] or "application/octet-stream")


@app.delete("/api/files/{file_id}", status_code=204, tags=["files"])
def delete_file(file_id: uuid.UUID) -> None:
    with connect() as db:
        record = db.execute("DELETE FROM drive_files WHERE id=%s RETURNING stored_name", (file_id,)).fetchone()
    if not record:
        raise HTTPException(status_code=404, detail="File not found")
    (STORAGE_ROOT / record["stored_name"]).unlink(missing_ok=True)
