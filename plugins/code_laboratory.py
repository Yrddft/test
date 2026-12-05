"""Code Laboratory: isolated Python project helper; never edits JARVIS itself."""
from pathlib import Path
import ast, subprocess, sys, os

ROOT = Path.home() / "Documents" / "JARVIS_Lab"
PLUGIN = {
    "name": "code_laboratory",
    "description": "Create and manage small Python projects inside the dedicated Documents/JARVIS_Lab workspace, syntax-check Python files, and run a selected script with a timeout. It does not modify JARVIS source files or run arbitrary shell commands.",
    "parameters": {"type": "OBJECT", "properties": {
        "action": {"type": "STRING", "description": "create_project, list_projects, write_file, check_file, or run_file"},
        "project": {"type": "STRING", "description": "Project folder name"},
        "filename": {"type": "STRING", "description": "Python filename inside the project"},
        "content": {"type": "STRING", "description": "File contents for write_file"},
    }, "required": ["action"]}
}

def _safe_project(name):
    name = str(name or "").strip()
    if not name or name in (".", "..") or any(c not in "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_- " for c in name):
        raise ValueError("Use a simple project name containing letters, numbers, spaces, _ or -.")
    path = (ROOT / name).resolve()
    if ROOT.resolve() not in path.parents:
        raise ValueError("Project path is outside the JARVIS_Lab workspace.")
    return path

def _safe_file(project, filename):
    filename = str(filename or "").strip()
    if not filename.endswith(".py") or Path(filename).name != filename:
        raise ValueError("Use a Python filename such as main.py (no subfolders).")
    path = (project / filename).resolve()
    if project.resolve() not in path.parents:
        raise ValueError("File path is outside the project.")
    return path

def run(parameters: dict, player=None, session_memory=None) -> str:
    p = parameters if isinstance(parameters, dict) else {}
    try:
        action = str(p.get("action", "")).lower()
        ROOT.mkdir(parents=True, exist_ok=True)
        if action == "list_projects":
            names = sorted(x.name for x in ROOT.iterdir() if x.is_dir())
            return "JARVIS Lab projects: " + (", ".join(names) if names else "none yet")
        project = _safe_project(p.get("project"))
        if action == "create_project":
            project.mkdir(parents=True, exist_ok=True)
            readme = project / "README.md"
            if not readme.exists(): readme.write_text(f"# {project.name}\n\nCreated by JARVIS Code Laboratory.\n", encoding="utf-8")
            return f"Created project folder: {project}"
        if not project.is_dir(): return f"Project does not exist: {project}. Use create_project first."
        file = _safe_file(project, p.get("filename"))
        if action == "write_file":
            content = str(p.get("content", ""))
            if len(content) > 200_000: return "File content exceeds the 200 KB safety limit."
            file.write_text(content, encoding="utf-8")
            return f"Saved {file.name} in {project.name}."
        if action == "check_file":
            source = file.read_text(encoding="utf-8")
            ast.parse(source, filename=str(file))
            return f"Syntax check passed: {file}"
        if action == "run_file":
            if not file.is_file(): return f"File not found: {file}"
            proc = subprocess.run([sys.executable, "-I", str(file)], cwd=str(project), capture_output=True, text=True, timeout=15, env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            out = (proc.stdout or "") + ("\nSTDERR:\n" + proc.stderr if proc.stderr else "")
            return f"Exit code: {proc.returncode}\n{out[-7000:] or '(no output)'}"
        return "Unknown action. Use create_project, list_projects, write_file, check_file, or run_file."
    except subprocess.TimeoutExpired:
        return "Sir, the script exceeded the 15-second limit and was stopped."
    except Exception as exc:
        return f"Sir, Code Laboratory failed: {exc}"
