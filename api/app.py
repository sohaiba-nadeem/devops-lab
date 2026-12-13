import os, time
import psycopg2, redis
from flask import Flask, jsonify, request

app = Flask(__name__)

def get_db():
    for _ in range(30):
        try:
            return psycopg2.connect(
                host=os.getenv("DB_HOST", "db"),
                dbname=os.getenv("DB_NAME", "notesdb"),
                user=os.getenv("DB_USER", "postgres"),
                password=os.getenv("DB_PASSWORD", "postgres"),
            )
        except psycopg2.OperationalError:
            time.sleep(2)
    raise RuntimeError("Database not reachable")

def init_db():
    conn = get_db()
    with conn, conn.cursor() as cur:
        cur.execute("CREATE TABLE IF NOT EXISTS notes (id SERIAL PRIMARY KEY, text TEXT NOT NULL)")
    conn.close()

cache = redis.Redis(host=os.getenv("REDIS_HOST", "cache"), port=6379, decode_responses=True)
init_db()

@app.get("/api/health")
def health():
    return jsonify(status="ok", visits=cache.incr("visits"))

@app.get("/api/notes")
def list_notes():
    conn = get_db()
    with conn, conn.cursor() as cur:
        cur.execute("SELECT id, text FROM notes ORDER BY id DESC")
        rows = [{"id": r[0], "text": r[1]} for r in cur.fetchall()]
    conn.close()
    return jsonify(rows)

@app.post("/api/notes")
def add_note():
    text = (request.get_json(silent=True) or {}).get("text", "").strip()
    if not text:
        return jsonify(error="text required"), 400
    conn = get_db()
    with conn, conn.cursor() as cur:
        cur.execute("INSERT INTO notes (text) VALUES (%s) RETURNING id", (text,))
        nid = cur.fetchone()[0]
    conn.close()
    return jsonify(id=nid, text=text), 201

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
