"""SQLite persistence for projects, messages, provenance-aware resources and asset requests."""
from __future__ import annotations
import json, os, sqlite3, time, uuid
from pathlib import Path
from urllib.parse import urlparse

def _json(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True)

class StudioStore:
    RESOURCE_STATUSES = {"pending_review", "approved", "rejected", "archived"}
    RESOURCE_KINDS = {"font","image","video","audio","music","sound_effect","icon","motion_template","template","document","web_source","official_doc","github_repo","color_palette","logo","other"}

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
              created_at REAL NOT NULL, added_by TEXT NOT NULL DEFAULT 'user',
              retrieved_at TEXT, reliability TEXT NOT NULL DEFAULT 'unverified',
              provenance_json TEXT NOT NULL DEFAULT '{}', tags_json TEXT NOT NULL DEFAULT '[]',
              topics_json TEXT NOT NULL DEFAULT '[]', approved_by TEXT, reviewed_at REAL
            );
            CREATE INDEX IF NOT EXISTS idx_resources_scope_status ON resources(project_id, status, kind);
            CREATE TABLE IF NOT EXISTS asset_requests (
              request_id TEXT PRIMARY KEY, project_id TEXT NOT NULL, request_key TEXT NOT NULL,
              title TEXT NOT NULL, kind TEXT NOT NULL, prompt TEXT, specs_json TEXT NOT NULL,
              requested_by_json TEXT NOT NULL, status TEXT NOT NULL, created_at REAL NOT NULL,
              UNIQUE(project_id, request_key)
            );
            """)
            cols = {r["name"] for r in db.execute("PRAGMA table_info(resources)")}
            migrations = {
                "added_by": "TEXT NOT NULL DEFAULT 'user'", "retrieved_at": "TEXT",
                "reliability": "TEXT NOT NULL DEFAULT 'unverified'",
                "provenance_json": "TEXT NOT NULL DEFAULT '{}'",
                "tags_json": "TEXT NOT NULL DEFAULT '[]'", "topics_json": "TEXT NOT NULL DEFAULT '[]'",
                "approved_by": "TEXT", "reviewed_at": "REAL"
            }
            for name, declaration in migrations.items():
                if name not in cols:
                    db.execute(f"ALTER TABLE resources ADD COLUMN {name} {declaration}")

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
        if not row: return None
        item = dict(row)
        item["state"] = json.loads(item.pop("state_json"))
        return item

    def update_project(self, project_id, state, status=None):
        now = time.time()
        with self._connect() as db:
            if status is None:
                db.execute("UPDATE projects SET state_json=?, updated_at=? WHERE project_id=?", (_json(state), now, project_id))
            else:
                db.execute("UPDATE projects SET state_json=?, status=?, updated_at=? WHERE project_id=?", (_json(state), status, now, project_id))

    def append_message(self, project_id, round_no, sender, recipient, intent, content, payload=None):
        item = {"message_id":str(uuid.uuid4()),"project_id":project_id,"round_no":int(round_no),
                "sender":sender,"recipient":recipient or "team","intent":intent or "contribution",
                "content":content,"payload_json":_json(payload or {}),"created_at":time.time()}
        with self._connect() as db:
            db.execute("INSERT INTO messages VALUES(?,?,?,?,?,?,?,?,?)", tuple(item.values()))
        item["payload"] = json.loads(item.pop("payload_json"))
        return item

    def list_messages(self, project_id):
        with self._connect() as db:
            rows = db.execute("SELECT * FROM messages WHERE project_id=? ORDER BY created_at, rowid", (project_id,)).fetchall()
        result = []
        for row in rows:
            item = dict(row); item["payload"] = json.loads(item.pop("payload_json")); result.append(item)
        return result

    @staticmethod
    def _clean_list(values):
        if values is None: return []
        if isinstance(values, str): values = [values]
        return sorted({str(v).strip() for v in values if str(v).strip()})

    @staticmethod
    def _validate_uri(uri):
        if uri is None or str(uri).strip() == "": return None
        value = str(uri).strip()
        scheme = urlparse(value).scheme.lower()
        if scheme and scheme not in {"https", "http", "file"}:
            raise ValueError("resource URI scheme must be https, http or file")
        return value

    def add_resource(self, title, kind, uri=None, description="", source="user", license="unknown",
                     status="pending_review", project_id=None, metadata=None, added_by="user",
                     retrieved_at=None, reliability="unverified", provenance=None, tags=None, topics=None):
        title = str(title or "").strip()
        kind = str(kind or "other").strip().lower()
        status = str(status or "pending_review").strip().lower()
        if not title: raise ValueError("resource title is required")
        if kind not in self.RESOURCE_KINDS: raise ValueError(f"unsupported resource kind: {kind}")
        if status not in self.RESOURCE_STATUSES: raise ValueError(f"unsupported resource status: {status}")
        rid = str(uuid.uuid4())
        with self._connect() as db:
            db.execute("""INSERT INTO resources
              (resource_id,project_id,title,kind,uri,description,source,license,status,metadata_json,
               created_at,added_by,retrieved_at,reliability,provenance_json,tags_json,topics_json)
              VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
              (rid,project_id,title,kind,self._validate_uri(uri),str(description or ""),str(source or "unknown"),
               str(license or "unknown"),status,_json(metadata or {}),time.time(),str(added_by or "user"),
               retrieved_at,str(reliability or "unverified"),_json(provenance or {}),
               _json(self._clean_list(tags)),_json(self._clean_list(topics))))
        return rid

    @staticmethod
    def _resource_dict(row):
        item = dict(row)
        for col, key in (("metadata_json","metadata"),("provenance_json","provenance"),("tags_json","tags"),("topics_json","topics")):
            item[key] = json.loads(item.pop(col))
        return item

    def get_resource(self, resource_id):
        with self._connect() as db:
            row = db.execute("SELECT * FROM resources WHERE resource_id=?", (resource_id,)).fetchone()
        return self._resource_dict(row) if row else None

    def list_resources(self, project_id=None, status=None, kind=None, include_global=True, limit=200):
        clauses, args = [], []
        if project_id is None: clauses.append("project_id IS NULL")
        elif include_global: clauses.append("(project_id=? OR project_id IS NULL)"); args.append(project_id)
        else: clauses.append("project_id=?"); args.append(project_id)
        if status: clauses.append("status=?"); args.append(status)
        if kind: clauses.append("kind=?"); args.append(kind)
        sql = "SELECT * FROM resources WHERE " + " AND ".join(clauses)
        sql += " ORDER BY CASE WHEN status='approved' THEN 0 ELSE 1 END, created_at DESC LIMIT ?"
        args.append(max(1,min(int(limit),500)))
        with self._connect() as db: rows = db.execute(sql,args).fetchall()
        return [self._resource_dict(row) for row in rows]

    def search_resources(self, query="", kind=None, limit=30, project_id=None,
                         include_pending=False, topics=None, tags=None):
        clauses, args = [], []
        if project_id is None: clauses.append("project_id IS NULL")
        else: clauses.append("(project_id=? OR project_id IS NULL)"); args.append(project_id)
        statuses = ("approved","pending_review") if include_pending else ("approved",)
        clauses.append("status IN (" + ",".join("?" for _ in statuses) + ")"); args.extend(statuses)
        if kind: clauses.append("kind=?"); args.append(kind)
        if query:
            like = f"%{query}%"
            clauses.append("(title LIKE ? OR description LIKE ? OR source LIKE ? OR tags_json LIKE ? OR topics_json LIKE ?)")
            args.extend([like,like,like,like,like])
        for value in self._clean_list(topics): clauses.append("topics_json LIKE ?"); args.append(f'%"{value}"%')
        for value in self._clean_list(tags): clauses.append("tags_json LIKE ?"); args.append(f'%"{value}"%')
        sql = "SELECT * FROM resources WHERE " + " AND ".join(clauses) + " ORDER BY created_at DESC LIMIT ?"
        args.append(max(1,min(int(limit),100)))
        with self._connect() as db: rows = db.execute(sql,args).fetchall()
        return [self._resource_dict(row) for row in rows]

    def review_resource(self, resource_id, status, reviewer):
        status = str(status).strip().lower()
        if status not in {"approved","rejected","archived","pending_review"}: raise ValueError("invalid review status")
        if not str(reviewer or "").strip(): raise ValueError("reviewer identity is required")
        with self._connect() as db:
            cur = db.execute("UPDATE resources SET status=?, approved_by=?, reviewed_at=? WHERE resource_id=?",
                             (status,str(reviewer),time.time(),resource_id))
            if cur.rowcount != 1: raise ValueError("unknown resource_id")
        return self.get_resource(resource_id)

    def add_asset_request(self, project_id, request):
        title = str(request.get("title", "فایل موردنیاز")).strip()
        kind = str(request.get("kind", "other")).strip().lower()
        key = str(request.get("request_key") or f"{kind}:{title.casefold()}").strip().casefold()
        requester = str(request.get("requested_by", "studio")).strip()
        with self._connect() as db:
            row = db.execute("SELECT * FROM asset_requests WHERE project_id=? AND request_key=?", (project_id,key)).fetchone()
            if row:
                names = json.loads(row["requested_by_json"])
                if requester not in names: names.append(requester)
                db.execute("UPDATE asset_requests SET requested_by_json=? WHERE request_id=?", (_json(names),row["request_id"]))
                return row["request_id"], False
            rid = str(uuid.uuid4())
            db.execute("INSERT INTO asset_requests VALUES(?,?,?,?,?,?,?,?,?,?)",
                       (rid,project_id,key,title,kind,request.get("prompt"),_json(request.get("specs",{})),_json([requester]),"open",time.time()))
            return rid, True

    def list_asset_requests(self, project_id, status=None):
        sql = "SELECT * FROM asset_requests WHERE project_id=?"; args = [project_id]
        if status: sql += " AND status=?"; args.append(status)
        sql += " ORDER BY created_at"
        with self._connect() as db: rows = db.execute(sql,args).fetchall()
        result = []
        for row in rows:
            item = dict(row); item["specs"] = json.loads(item.pop("specs_json"))
            item["requested_by"] = json.loads(item.pop("requested_by_json")); result.append(item)
        return result
