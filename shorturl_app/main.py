import os
import random
import string
import sqlite3
from fastapi import FastAPI, HTTPException, status
from fastapi.responses import RedirectResponse
from pydantic import BaseModel, Field, HttpUrl

DATA_DIR = os.getenv("DATA_DIR", "/app/data")
os.makedirs(DATA_DIR, exist_ok=True)
DB_PATH = os.path.join(DATA_DIR, "shorturl.db")

app = FastAPI(title="Short URL API", version="1.0.0")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS links (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            short_id TEXT UNIQUE NOT NULL,
            full_url TEXT NOT NULL
        )
    """)
    conn.commit()
    conn.close()


init_db()


class ShortenIn(BaseModel):
    url: HttpUrl = Field(..., description="Полный URL, который надо сократить")


class ShortenOut(BaseModel):
    short_id: str
    short_url: str


class StatsOut(BaseModel):
    short_id: str
    full_url: str


def make_short_id(length: int = 6) -> str:
    chars = string.ascii_letters + string.digits
    return "".join(random.choice(chars) for _ in range(length))


@app.post("/shorten", response_model=ShortenOut, status_code=status.HTTP_201_CREATED, tags=["links"])
def shorten(payload: ShortenIn):
    conn = sqlite3.connect(DB_PATH)

    short_id = make_short_id()
    while conn.execute(
        "SELECT 1 FROM links WHERE short_id = ?", (short_id,)
    ).fetchone():
        short_id = make_short_id()

    conn.execute(
        "INSERT INTO links (short_id, full_url) VALUES (?, ?)",
        (short_id, str(payload.url)),
    )
    conn.commit()
    conn.close()

    return {"short_id": short_id, "short_url": f"http://localhost:8001/{short_id}"}


@app.get("/stats/{short_id}", response_model=StatsOut, tags=["links"])
def stats(short_id: str):
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT short_id, full_url FROM links WHERE short_id = ?", (short_id,)
    ).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(404, "Short link not found")
    return {"short_id": row[0], "full_url": row[1]}


@app.get("/{short_id}", tags=["links"])
def redirect(short_id: str):
    if short_id in ("docs", "redoc", "openapi.json"):
        raise HTTPException(404, "Not found")
    conn = sqlite3.connect(DB_PATH)
    row = conn.execute(
        "SELECT full_url FROM links WHERE short_id = ?", (short_id,)
    ).fetchone()
    conn.close()
    if row is None:
        raise HTTPException(404, "Short link not found")
    return RedirectResponse(row[0], status_code=status.HTTP_307_TEMPORARY_REDIRECT)