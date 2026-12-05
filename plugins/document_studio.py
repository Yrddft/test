"""Document Studio: create standalone documents in a dedicated output folder."""
from pathlib import Path
import csv, json, re

OUT = Path.home() / "Documents" / "JARVIS_Documents"
PLUGIN = {
    "name": "document_studio",
    "description": "Create a document from user-provided content as TXT, Markdown, CSV, JSON, PDF, or DOCX in Documents/JARVIS_Documents. This is document generation only, not the existing chat, memory, or project manager.",
    "parameters": {"type": "OBJECT", "properties": {
        "action": {"type": "STRING", "description": "create"},
        "filename": {"type": "STRING", "description": "Output filename including extension"},
        "content": {"type": "STRING", "description": "Document text, JSON text, or CSV rows as JSON array"},
    }, "required": ["action", "filename", "content"]}
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    p = parameters if isinstance(parameters, dict) else {}
    try:
        if str(p.get("action", "create")).lower() != "create": return "Use action=create."
        name = str(p.get("filename", "")).strip()
        if not re.fullmatch(r"[A-Za-z0-9 _.-]{1,100}\.(txt|md|csv|json|pdf|docx)", name, re.I):
            return "Use a safe filename ending in .txt, .md, .csv, .json, .pdf, or .docx."
        content = str(p.get("content", ""))
        if len(content) > 500_000: return "Document content exceeds the 500 KB limit."
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / name
        if path.exists():
            return f"I did not overwrite the existing document: {path}. Choose a new filename."
        ext = path.suffix.lower()
        if ext in (".txt", ".md"):
            path.write_text(content, encoding="utf-8")
        elif ext == ".json":
            obj = json.loads(content)
            path.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")
        elif ext == ".csv":
            rows = json.loads(content)
            if not isinstance(rows, list) or len(rows) > 10000: return "CSV content must be a JSON array of rows (maximum 10,000)."
            with path.open("w", newline="", encoding="utf-8-sig") as f:
                if rows and isinstance(rows[0], dict):
                    writer = csv.DictWriter(f, fieldnames=list(rows[0].keys())); writer.writeheader(); writer.writerows(rows)
                else: csv.writer(f).writerows(rows)
        elif ext == ".pdf":
            try: from reportlab.lib.pagesizes import A4; from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer; from reportlab.lib.styles import getSampleStyleSheet
            except ImportError: return "PDF creation needs ReportLab. Install with: python -m pip install reportlab"
            doc = SimpleDocTemplate(str(path), pagesize=A4); styles = getSampleStyleSheet(); story = []
            for block in content.split("\n\n"):
                safe = block.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace("\n", "<br/>")
                story.extend([Paragraph(safe or " ", styles["BodyText"]), Spacer(1, 8)])
            doc.build(story)
        elif ext == ".docx":
            try: from docx import Document
            except ImportError: return "DOCX creation needs python-docx. Install with: python -m pip install python-docx"
            doc = Document()
            for para in content.split("\n\n"): doc.add_paragraph(para)
            doc.save(str(path))
        return f"Document created: {path}"
    except Exception as exc:
        return f"Sir, Document Studio failed: {exc}"
