"""SQLite persistence for projects, agent messages and shared resources."""
from __future__ import annotations
import json
import os
import sqlite3
import time
import uuid
from pathlib import Path


def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)


class StudioStore:
    def __init__(self, path=None):
        self.path = str(path or os.getenv("NOKTEBIN_STUDIO_DB", ".data/noktebin-studio.sqlite3"))
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        self._init()

    def _connect(self):
        db = sqlite3.connect(self.path, timeout=20)
        db.row_factory = sqlite3.Row
        return db

    def _init(self):
        with self._connect() as db:
            db.executescript("""
            CREATE TABLE IF NOT EXISTS projects (
              project_id TEXT PRIMARY KEY, topic TEXT NOT NULL, status TEXT NOT NULL,
              state_json TEXT NOT NULL, created_at REAL NOT NULL, updated_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS messages (
              message_id TEXT PRIMARY KEY, project_id TEXT NOT NULL, round_no INTEGER NOT NULL,
              sender TEXT NOT NULL, recipient TEXT NOT NULL, intent TEXT NOT NULL,
              content TEXT NOT NULL, payload_json TEXT NOT NULL, created_at REAL NOT NULL
            );
            CREATE INDEX IF NOT EXISTS idx_messages_project ON messages(project_id, created_at);
            CREATE TABLE IF NOT EXISTS resources (
              resource_id TEXT PRIMARY KEY, project_id TEXT, title TEXT NOT NULL,
              kind TEXT NOT NULL, uri TEXT, description TEXT, source TEXT,
              license TEXT, status TEXT NOT NULL, metadata_json TEXT NOT NULL,
              created_at REAL NOT NULL
            );
            CREATE TABLE IF NOT EXISTS asset_requests (
              request_id TEXT PRIMARY KEY, project_id TEXT NOT NULL, request_key TEXT NOT NULL,
              title TEXT NOT NULL, kind TEXT NOT NULL, prompt TEXT, specs_json TEXT NOT NULL,
              requested_by_json TEXT NOT NULL, status TEXT NOT NULL, created_at REAL NOT NULL,
              UNIQUE(project_id, request_key)
            );
            """)

    def create_project(self, topic, state, project_id=None):
        project_id = project_id or str(uuid.uuid4())
        now = time.time()
        with self._connect() as db:
            db.execute("INSERT INTO projects VALUES(?,?,?,?,?,?)",
                       (project_id, topic, "created", _json(state), now, now))
        return project_id

    def get_project(self, project_id):
        with self._connect() as db:
            row = db.execute("SELECT * FROM projects WHERE project_id=?", (project_id,)).fetchone()
        if not row:
            return None
        item = dict(row)
        item["state"] = json.loads(item.pop("state_json"))
        return item

    def update_project(self, project_id, state, status=None):
        now = time.time()
        with self._connect() as db:
            if status is None:
                db.execute("UPDATE projects SET state_json=?, updated_at=? WHERE project_id=?",
                           (_json(state), now, project_id))
            else:
                db.execute("UPDATE projects SET state_json=?, status=?, updated_at=? WHERE project_id=?",
                           (_json(state), status, now, project_id))

    def append_message(self, project_id, round_no, sender, recipient, intent, content, payload=None):
        item = {
            "message_id": str(uuid.uuid4()), "project_id": project_id, "round_no": int(round_no),
            "sender": sender, "recipient": recipient or "team", "intent": intent or "contribution",
            "content": content, "payload_json": _json(payload or {}), "created_at": time.time()
        }
        with self._connect() as db:
            db.execute("INSERT INTO messages VALUES(?,?,?,?,?,?,?,?,?)", tuple(item.values()))
        item["payload"] = json.loads(item.pop("payload_json"))
        return item

    def list_messages(self, project_id):
        with self._connect() as db:
            rows = db.execute("SELECT * FROM messages WHERE project_id=? ORDER BY created_at, rowid",
                              (project_id,)).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["payload"] = json.loads(item.pop("payload_json"))
            result.append(item)
        return result

    def add_resource(self, title, kind, uri=None, description="", source="user", license="unknown",
                     status="pending_review", project_id=None, metadata=None):
        resource_id = str(uuid.uuid4())
        with self._connect() as db:
            db.execute("INSERT INTO resources VALUES(?,?,?,?,?,?,?,?,?,?,?)",
                       (resource_id, project_id, title, kind, uri, description, source, license,
                        status, _json(metadata or {}), time.time()))
        return resource_id

    def search_resources(self, query="", kind=None, limit=30):
        sql = "SELECT * FROM resources WHERE status IN ('approved','pending_review')"
        args = []
        if kind:
            sql += " AND kind=?"; args.append(kind)
        if query:
            sql += " AND (title LIKE ? OR description LIKE ?)"
            args.extend([f"%{query}%", f"%{query}%"])
        sql += " ORDER BY created_at DESC LIMIT ?"; args.append(int(limit))
        with self._connect() as db:
            rows = db.execute(sql, args).fetchall()
        out = []
        for row in rows:
            item = dict(row)
            item["metadata"] = json.loads(item.pop("metadata_json"))
            out.append(item)
        return out

    def add_asset_request(self, project_id, request):
        title = str(request.get("title", "فایل موردنیاز")).strip()
        kind = str(request.get("kind", "other")).strip().lower()
        key = str(request.get("request_key") or f"{kind}:{title.casefold()}").strip().casefold()
        requester = str(request.get("requested_by", "studio")).strip()
        with self._connect() as db:
            row = db.execute("SELECT * FROM asset_requests WHERE project_id=? AND request_key=?",
                             (project_id, key)).fetchone()
            if row:
                names = json.loads(row["requested_by_json"])
                if requester not in names:
                    names.append(requester)
                db.execute("UPDATE asset_requests SET requested_by_json=? WHERE request_id=?",
                           (_json(names), row["request_id"]))
                return row["request_id"], False
            request_id = str(uuid.uuid4())
            db.execute("INSERT INTO asset_requests VALUES(?,?,?,?,?,?,?,?,?,?)",
                       (request_id, project_id, key, title, kind, request.get("prompt"),
                        _json(request.get("specs", {})), _json([requester]), "open", time.time()))
            return request_id, True

    def list_asset_requests(self, project_id, status=None):
        sql = "SELECT * FROM asset_requests WHERE project_id=?"
        args = [project_id]
        if status:
            sql += " AND status=?"; args.append(status)
        sql += " ORDER BY created_at"
        with self._connect() as db:
            rows = db.execute(sql, args).fetchall()
        result = []
        for row in rows:
            item = dict(row)
            item["specs"] = json.loads(item.pop("specs_json"))
            item["requested_by"] = json.loads(item.pop("requested_by_json"))
            result.append(item)
        return result
