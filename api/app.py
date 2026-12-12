from flask import Flask, request
import sqlite3 
from contextlib import closing

app = Flask(__name__)


@app.get("/api/health")
def health():
    return {"status": "ok"}


def open_messages_db():
    db = sqlite3.connect("/data/messages.db")
    db.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY,
            message TEXT NOT NULL
        )
    """)
    return db


@app.post("/api/messages")
def add_message():
    data = request.get_json(silent=True)
    message = data.get("message") if isinstance(data, dict) else None

    if not isinstance(message, str) or not message.strip():
        return {"error": "message is required"}, 400

    with closing(open_messages_db()) as db:
        cursor = db.execute("INSERT INTO messages (message) VALUES (?)", (message,))
        db.commit()
        return {"id": cursor.lastrowid, "message": message}, 201


@app.get("/api/messages")
def list_messages():
    with closing(open_messages_db()) as db:
        rows = db.execute("SELECT id, message FROM messages ORDER BY id").fetchall()
    return [{"id": row[0], "message": row[1]} for row in rows]
    
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)