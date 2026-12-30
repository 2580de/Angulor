"""Z1 hybrid chatbot API: local knowledge first, optional Gemini second."""
from __future__ import annotations

import os
import re
import sqlite3
from datetime import datetime, timezone
from difflib import SequenceMatcher
from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = Path(os.getenv("Z1_DB_PATH", str(ROOT / "data" / "z1.sqlite3")))
STATIC_DIR = ROOT / "frontend"
SIMILARITY_THRESHOLD = float(os.getenv("Z1_SIMILARITY_THRESHOLD", "0.72"))
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

app = FastAPI(title="Z1 Chatbot API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)


class LearnRequest(BaseModel):
    question: str = Field(min_length=3, max_length=1000)
    answer: str = Field(min_length=1, max_length=5000)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def normalize(text: str) -> str:
    return " ".join(re.findall(r"[a-z0-9]+", text.lower()))


def similarity(left: str, right: str) -> float:
    """Combine character similarity and token overlap into a simple score."""
    a, b = normalize(left), normalize(right)
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    ta, tb = set(a.split()), set(b.split())
    overlap = len(ta & tb) / max(1, len(ta | tb))
    sequence = SequenceMatcher(None, a, b).ratio()
    return 0.55 * sequence + 0.45 * overlap


def connect() -> sqlite3.Connection:
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db


def init_db() -> None:
    with connect() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS knowledge (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question TEXT NOT NULL,
                normalized_question TEXT NOT NULL UNIQUE,
                answer TEXT NOT NULL,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        """)
        db.execute("""
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT NOT NULL,
                bot_answer TEXT NOT NULL,
                source TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        # Small starter knowledge set. INSERT OR IGNORE preserves user edits.
        starters = [
            ("What is a neuron?", "A neuron is a computational unit that receives inputs, combines them using weights and a bias, then applies an activation function to produce an output."),
            ("What is Python?", "Python is a general-purpose programming language known for readable syntax and a large ecosystem of libraries."),
            ("What is a database?", "A database is an organised collection of information that software can store, search, update and retrieve."),
        ]
        for question, answer in starters:
            db.execute(
                "INSERT OR IGNORE INTO knowledge "
                "(question, normalized_question, answer, created_at, updated_at) VALUES (?, ?, ?, ?, ?)",
                (question, normalize(question), answer, now_iso(), now_iso()),
            )


def find_knowledge(question: str) -> Optional[dict]:
    with connect() as db:
        rows = db.execute("SELECT question, answer FROM knowledge").fetchall()
    best, best_score = None, 0.0
    for row in rows:
        score = similarity(question, row["question"])
        if score > best_score:
            best, best_score = row, score
    if best and best_score >= SIMILARITY_THRESHOLD:
        return {"question": best["question"], "answer": best["answer"], "score": round(best_score, 3)}
    return None


def ask_gemini(message: str) -> Optional[str]:
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        return None
    try:
        from google import genai
        client = genai.Client(api_key=api_key)
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=(
                "You are Z1, a clear and careful learning assistant. "
                "Answer accurately, explain uncertainty, and do not claim to have learned "
                "a fact permanently unless it has been saved in the knowledge base.\n\n"
                f"User question: {message}"
            ),
        )
        answer = getattr(response, "text", None)
        return answer.strip() if answer else None
    except Exception:
        # The local chatbot must remain usable when the API is unavailable or quota-limited.
        return None


def save_conversation(message: str, answer: str, source: str) -> None:
    with connect() as db:
        db.execute(
            "INSERT INTO conversations (user_message, bot_answer, source, created_at) VALUES (?, ?, ?, ?)",
            (message, answer, source, now_iso()),
        )


@app.on_event("startup")
def startup() -> None:
    init_db()


@app.get("/api/health")
def health():
    return {"status": "ok", "name": "Z1", "gemini_enabled": bool(os.getenv("GEMINI_API_KEY", "").strip())}


@app.post("/api/chat")
def chat(request: ChatRequest):
    message = request.message.strip()
    match = find_knowledge(message)
    if match:
        answer = match["answer"]
        source = "local_memory"
        return_value = {"answer": answer, "source": source, "similarity": match["score"]}
    else:
        answer = ask_gemini(message)
        if answer:
            source = "gemini"
        else:
            source = "fallback"
            answer = (
                "I don't have a reliable answer in my saved knowledge yet, and the AI service "
                "is unavailable or not configured. You can teach me using the 'Teach Z1' panel."
            )
        return_value = {"answer": answer, "source": source, "similarity": None}
    save_conversation(message, answer, source)
    return return_value


@app.post("/api/learn")
def learn(request: LearnRequest):
    question, answer = request.question.strip(), request.answer.strip()
    key = normalize(question)
    if not key:
        return {"saved": False, "message": "Please provide a valid question."}
    stamp = now_iso()
    with connect() as db:
        db.execute(
            """INSERT INTO knowledge
               (question, normalized_question, answer, created_at, updated_at)
               VALUES (?, ?, ?, ?, ?)
               ON CONFLICT(normalized_question) DO UPDATE SET
                 question=excluded.question,
                 answer=excluded.answer,
                 updated_at=excluded.updated_at""",
            (question, key, answer, stamp, stamp),
        )
    return {"saved": True, "message": "Z1 saved that answer in its local knowledge base."}


@app.get("/api/history")
def history(limit: int = 30):
    limit = max(1, min(limit, 100))
    with connect() as db:
        rows = db.execute(
            "SELECT user_message, bot_answer, source, created_at FROM conversations ORDER BY id DESC LIMIT ?",
            (limit,),
        ).fetchall()
    return {"items": [dict(row) for row in reversed(rows)]}


@app.get("/api/knowledge")
def knowledge():
    with connect() as db:
        rows = db.execute(
            "SELECT question, answer, updated_at FROM knowledge ORDER BY question COLLATE NOCASE"
        ).fetchall()
    return {"items": [dict(row) for row in rows]}


if STATIC_DIR.exists():
    app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="frontend")
