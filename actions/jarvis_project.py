"""Persistent project context management."""
from __future__ import annotations
import json
from core.project_context import upsert, list_projects, get


def handler(params: dict, **_) -> str:
    op = str(params.get("operation") or "list").lower().strip()
    if op == "list":
        return json.dumps(list_projects(), ensure_ascii=False, indent=2)
    if op == "get":
        item = get(str(params.get("name") or ""))
        return json.dumps(item or {"status": "not_found"}, ensure_ascii=False, indent=2)
    if op == "set":
        name = str(params.get("name") or "").strip()
        path = str(params.get("path") or "").strip()
        if not name or not path:
            return "status=failed name and path are required"
        return json.dumps(upsert(name, path, str(params.get("notes") or "")), ensure_ascii=False)
    return "status=failed unsupported operation"


TOOL = {
    "name": "jarvis_project",
    "description": "Remember and retrieve named project workspaces and their notes. Read/write only to JARVIS project metadata.",
    "parameters": {"type": "OBJECT", "properties": {
        "operation": {"type": "STRING", "enum": ["list", "get", "set"]},
        "name": {"type": "STRING"},
        "path": {"type": "STRING"},
        "notes": {"type": "STRING"},
    }, "required": ["operation"]},
    "handler": handler,
    "tier": "core",
    "brief": "Persistent project workspace context.",
}
