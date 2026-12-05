"""App Compatibility Doctor: diagnose an executable or Python import without modifying it."""
from pathlib import Path
import importlib.util, sys, shutil

PLUGIN = {
    "name": "app_compatibility_doctor",
    "description": "Diagnose application or Python dependency compatibility: inspect an executable's existence and file metadata, or test whether a Python module imports in JARVIS's exact interpreter. It never installs, upgrades, or changes software automatically.",
    "parameters": {"type": "OBJECT", "properties": {
        "action": {"type": "STRING", "description": "python_module or executable"},
        "target": {"type": "STRING", "description": "Python module name or full executable path / command name"},
    }, "required": ["action", "target"]}
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    p = parameters if isinstance(parameters, dict) else {}
    try:
        action, target = str(p.get("action", "")).lower(), str(p.get("target", "")).strip()
        if not target or len(target) > 260: return "Provide a valid module name or executable path."
        if action == "python_module":
            if not target.replace("_", "").replace(".", "").isalnum(): return "Module name contains unsupported characters."
            spec = importlib.util.find_spec(target)
            if spec is None: return f"Module '{target}' is NOT importable by {sys.executable}.\nSuggested check: \"{sys.executable}\" -m pip show {target}"
            return f"Module '{target}' is discoverable.\nInterpreter: {sys.executable}\nOrigin: {spec.origin or '(namespace/built-in)'}"
        if action == "executable":
            candidate = Path(target).expanduser()
            resolved = str(candidate) if candidate.is_file() else shutil.which(target)
            if not resolved: return f"Executable '{target}' was not found in the supplied path or PATH."
            stat = Path(resolved).stat()
            return (f"Executable found: {resolved}\nSize: {stat.st_size:,} bytes\n"
                    f"Modified: {stat.st_mtime:.0f} (Unix timestamp).\n"
                    "I did not launch the executable during this diagnostic.")
        return "Unknown action. Use python_module or executable."
    except Exception as exc:
        return f"Sir, App Compatibility Doctor failed: {exc}"
