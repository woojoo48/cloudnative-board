"""게시판 백엔드 (Flask REST API).

API
  GET    /api/posts          글 목록
  GET    /api/posts/<id>     글 하나
  POST   /api/posts          글 작성   {"title", "content", "author"}
  PUT    /api/posts/<id>     글 수정   {"title", "content"}
  DELETE /api/posts/<id>     글 삭제
  GET    /api/health         상태 확인 (버전 포함)
  GET    /metrics            Prometheus 지표 (prometheus-flask-exporter)
"""
import os
import time

import psycopg2
import psycopg2.extras
from flask import Flask, jsonify, request
from prometheus_flask_exporter import PrometheusMetrics

APP_VERSION = os.environ.get("APP_VERSION", "dev")

DB = {
    "host": os.environ.get("DB_HOST", "postgres"),
    "port": int(os.environ.get("DB_PORT", "5432")),
    "dbname": os.environ.get("DB_NAME", "board"),
    "user": os.environ.get("DB_USER", "board"),
    "password": os.environ.get("DB_PASSWORD", ""),
}

app = Flask(__name__)
# group_by="url_rule": /api/posts/1, /api/posts/2 ... 를 /api/posts/<int:post_id> 하나로 묶어 수집
metrics = PrometheusMetrics(app, group_by="url_rule")
metrics.info("board_backend_info", "Board backend", version=APP_VERSION)


def run(sql, params=(), fetch=None):
    """SQL 하나를 실행하고 커밋한다. fetch: None | 'one' | 'all'."""
    conn = psycopg2.connect(**DB, connect_timeout=5)
    try:
        with conn, conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(sql, params)
            if fetch == "one":
                return cur.fetchone()
            if fetch == "all":
                return cur.fetchall()
            return cur.rowcount
    finally:
        conn.close()


def init_db():
    """DB가 뜰 때까지 기다렸다가 테이블을 만든다."""
    for attempt in range(1, 61):
        try:
            run(
                """
                CREATE TABLE IF NOT EXISTS posts (
                    id         SERIAL PRIMARY KEY,
                    title      VARCHAR(200) NOT NULL,
                    content    TEXT         NOT NULL DEFAULT '',
                    author     VARCHAR(50)  NOT NULL DEFAULT '익명',
                    created_at TIMESTAMPTZ  NOT NULL DEFAULT now(),
                    updated_at TIMESTAMPTZ  NOT NULL DEFAULT now()
                )
                """
            )
            print(f"DB ready (attempt {attempt})", flush=True)
            return
        except psycopg2.OperationalError as e:
            print(f"DB not ready (attempt {attempt}): {e}", flush=True)
            time.sleep(5)
    raise SystemExit("DB connection failed")


def serialize(row):
    row = dict(row)
    for key in ("created_at", "updated_at"):
        row[key] = row[key].isoformat()
    return row


def read_body(require_title=True):
    data = request.get_json(silent=True) or {}
    title = str(data.get("title", "")).strip()
    content = str(data.get("content", ""))
    author = str(data.get("author", "")).strip() or "익명"
    if require_title and not title:
        return None, (jsonify(error="title is required"), 400)
    if len(title) > 200 or len(author) > 50:
        return None, (jsonify(error="title/author too long"), 400)
    return {"title": title, "content": content, "author": author}, None


@app.get("/api/health")
def health():
    return jsonify(status="ok", version=APP_VERSION)


@app.get("/api/posts")
def list_posts():
    rows = run("SELECT * FROM posts ORDER BY id DESC", fetch="all")
    return jsonify([serialize(r) for r in rows])


@app.get("/api/posts/<int:post_id>")
def get_post(post_id):
    row = run("SELECT * FROM posts WHERE id = %s", (post_id,), fetch="one")
    if row is None:
        return jsonify(error="not found"), 404
    return jsonify(serialize(row))


@app.post("/api/posts")
def create_post():
    body, err = read_body()
    if err:
        return err
    row = run(
        "INSERT INTO posts (title, content, author) VALUES (%s, %s, %s) RETURNING *",
        (body["title"], body["content"], body["author"]),
        fetch="one",
    )
    return jsonify(serialize(row)), 201


@app.put("/api/posts/<int:post_id>")
def update_post(post_id):
    body, err = read_body()
    if err:
        return err
    row = run(
        "UPDATE posts SET title = %s, content = %s, updated_at = now() WHERE id = %s RETURNING *",
        (body["title"], body["content"], post_id),
        fetch="one",
    )
    if row is None:
        return jsonify(error="not found"), 404
    return jsonify(serialize(row))


@app.delete("/api/posts/<int:post_id>")
def delete_post(post_id):
    if run("DELETE FROM posts WHERE id = %s", (post_id,)) == 0:
        return jsonify(error="not found"), 404
    return "", 204


init_db()
