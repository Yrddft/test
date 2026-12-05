"""Database Engineer: inspect, read-only query, and backup SQLite databases."""
from pathlib import Path
import sqlite3, json

PLUGIN = {
    "name": "database_engineer",
    "description": "Inspect a SQLite database, run a read-only SELECT query, check integrity, or create a backup. This plugin never writes SQL changes to the source database; use a backup and a separate database tool for modifications.",
    "parameters": {"type": "OBJECT", "properties": {
        "action": {"type": "STRING", "description": "inspect, query, integrity_check, or backup"},
        "database_path": {"type": "STRING", "description": "Path to a SQLite database"},
        "sql": {"type": "STRING", "description": "A single read-only SELECT query"},
        "backup_path": {"type": "STRING", "description": "Destination path for a backup"},
    }, "required": ["action", "database_path"]}
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    p = parameters if isinstance(parameters, dict) else {}
    try:
        path = Path(str(p.get("database_path", "")).strip()).expanduser()
        if not path.is_file(): return "Sir, provide an existing SQLite database path."
        if path.stat().st_size > 2_000_000_000: return "Database exceeds the 2 GB safety limit."
        action = str(p.get("action", "inspect")).lower()
        if action == "backup":
            dest = Path(str(p.get("backup_path", "")).strip()).expanduser()
            if not str(dest) or dest.resolve() == path.resolve(): return "Provide a different backup_path."
            dest.parent.mkdir(parents=True, exist_ok=True)
            with sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True) as src, sqlite3.connect(str(dest)) as dst: src.backup(dst)
            return f"SQLite backup created: {dest}"
        with sqlite3.connect(f"file:{path.as_posix()}?mode=ro", uri=True) as db:
            db.row_factory = sqlite3.Row
            if action == "integrity_check": return "Integrity check: " + str(db.execute("PRAGMA integrity_check").fetchone()[0])
            if action == "inspect":
                tables = [r[0] for r in db.execute("SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
                lines = [f"Database: {path}", f"Tables ({len(tables)}):"]
                for table in tables[:100]:
                    safe = table.replace('"', '""')
                    cols = db.execute(f'PRAGMA table_info("{safe}")').fetchall()
                    lines.append(f"- {table}: " + ", ".join(f"{c['name']} ({c['type']})" for c in cols))
                return "\n".join(lines)
            if action == "query":
                sql = str(p.get("sql", "")).strip()
                if not sql.lower().startswith("select ") or ";" in sql.rstrip(";"):
                    return "Only one read-only SELECT statement is allowed."
                rows = db.execute(sql).fetchmany(101)
                if not rows: return "Query returned no rows."
                return json.dumps([dict(r) for r in rows[:100]], ensure_ascii=False, indent=2, default=str) + ("\n(Results limited to 100 rows.)" if len(rows) > 100 else "")
        return "Unknown action. Use inspect, query, integrity_check, or backup."
    except Exception as exc:
        return f"Sir, Database Engineer failed: {exc}"
