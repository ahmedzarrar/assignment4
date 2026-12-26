import asyncio, html, os
from pathlib import Path

import psycopg2
from fastapi import FastAPI, Form
from fastapi.concurrency import run_in_threadpool
from fastapi.responses import HTMLResponse, RedirectResponse

app = FastAPI()
DELAY = float(Path(__file__).with_name("RESPONSE_DELAY").read_text().strip())


def query(sql, params=None):
    conn = psycopg2.connect(
        host=os.getenv("DB_HOST", "db"),
        dbname=os.getenv("DB_NAME", "notes"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.environ["DB_PASSWORD"],
        connect_timeout=3,
    )
    try:
        with conn, conn.cursor() as cur:
            cur.execute("CREATE TABLE IF NOT EXISTS notes (id SERIAL PRIMARY KEY, body TEXT NOT NULL)")
            cur.execute(sql, params)
            return cur.fetchall() if cur.description else []
    finally:
        conn.close()


@app.get("/health")
async def health():
    return {"status": "ok"}


@app.get("/", response_class=HTMLResponse)
async def home():
    await asyncio.sleep(DELAY)  # non-blocking, so /health still answers
    rows = await run_in_threadpool(query, "SELECT body FROM notes ORDER BY id DESC LIMIT 20")
    items = "".join(f"<li>{html.escape(r[0])}</li>" for r in rows)
    return f"""<h1>Notes</h1>
<form method="post" action="/add"><input name="body" required><button>Add</button></form>
<ul>{items}</ul>"""


@app.post("/add")
def add(body: str = Form(...)):
    query("INSERT INTO notes (body) VALUES (%s)", (body,))
    return RedirectResponse("/", status_code=303)
