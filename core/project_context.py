"""Lightweight persistent project workspace context for JARVIS."""
from __future__ import annotations
import json
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
DATA.mkdir(parents=True, exist_ok=True)
FILE = DATA / "projects.json"


def _load() -> dict:
    try:
        obj = json.loads(FILE.read_text(encoding="utf-8"))
        return obj if isinstance(obj, dict) else {}
    except Exception:
        return {}


def _save(obj: dict) -> None:
    tmp = FILE.with_suffix(".tmp")
    tmp.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(FILE)


def upsert(name: str, path: str, notes: str = "") -> dict:
    data = _load()
    item = {"name": name, "path": str(Path(path).expanduser()), "notes": notes, "updated_at": time.time()}
    data[name] = item
    _save(data)
    return item


def list_projects() -> list[dict]:
    return list(_load().values())


def get(name: str) -> dict | None:
    return _load().get(name)
