"""A tiny in-memory notes API.

Kept deliberately small on purpose: one file, no database, no background
workers. The interesting part of this repository is the container around it.
"""

from __future__ import annotations

import itertools
from datetime import datetime, timezone

from flask import Flask, jsonify, request

app = Flask(__name__)

_notes: dict[int, dict] = {}
_ids = itertools.count(1)


def reset_store() -> None:
    """Empty the in-memory store. The tests call this between cases."""
    global _ids
    _notes.clear()
    _ids = itertools.count(1)


@app.get("/healthz")
def healthz():
    return {"status": "ok"}


@app.get("/")
def index():
    return {
        "service": "notes-api",
        "endpoints": [
            "GET /healthz",
            "GET /api/notes",
            "POST /api/notes",
            "GET /api/notes/<id>",
        ],
    }


@app.get("/api/notes")
def list_notes():
    return {"notes": list(_notes.values()), "count": len(_notes)}


@app.post("/api/notes")
def create_note():
    payload = request.get_json(silent=True) or {}
    text = payload.get("text")
    if not isinstance(text, str) or not text.strip():
        return jsonify(error="field 'text' is required and must be a non-empty string"), 400
    note_id = next(_ids)
    note = {
        "id": note_id,
        "text": text.strip(),
        "created_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
    _notes[note_id] = note
    return jsonify(note), 201


@app.get("/api/notes/<int:note_id>")
def get_note(note_id: int):
    note = _notes.get(note_id)
    if note is None:
        return jsonify(error="note not found"), 404
    return jsonify(note)
