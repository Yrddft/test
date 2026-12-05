"""Runtime diagnostics exposed as a normal JARVIS tool."""
from __future__ import annotations
import json
import platform
import sys
from pathlib import Path


def handler(params: dict, player=None, **_) -> str:
    root = Path(__file__).resolve().parent.parent
    result = {
        "python": sys.version,
        "platform": platform.platform(),
        "executable": sys.executable,
        "project_root": str(root),
        "modules": {},
    }
    modules = ["PyQt6", "requests", "psutil", "google.genai", "fastapi", "cryptography", "playwright"]
    for name in modules:
        try:
            __import__(name)
            result["modules"][name] = "ok"
        except Exception as exc:
            result["modules"][name] = f"missing: {exc}"
    return json.dumps(result, indent=2)


TOOL = {
    "name": "jarvis_diagnostics",
    "description": "Inspect JARVIS runtime, Python, platform and important dependency health. Read-only.",
    "parameters": {"type": "OBJECT", "properties": {}},
    "handler": handler,
    "tier": "core",
    "brief": "Read-only JARVIS health and dependency diagnostics.",
}
