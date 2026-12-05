"""Presentation Commander: control a running Microsoft PowerPoint slideshow via COM."""
import sys

PLUGIN = {
    "name": "presentation_commander",
    "description": "Control an already-open Microsoft PowerPoint presentation: start the slide show, move next/previous, jump to first/last slide, or report slide status. Requires Microsoft PowerPoint and pywin32. It does not create slides or control unrelated windows.",
    "parameters": {"type": "OBJECT", "properties": {
        "action": {"type": "STRING", "description": "start, next, previous, first, last, or status"},
    }, "required": ["action"]}
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    try:
        if sys.platform != "win32": return "Presentation Commander requires Windows."
        try: import pythoncom; import win32com.client
        except ImportError: return "Presentation Commander needs pywin32. Install in JARVIS's Python: python -m pip install pywin32"
        action = str((parameters or {}).get("action", "status")).lower()
        pythoncom.CoInitialize()
        try:
            app = win32com.client.GetActiveObject("PowerPoint.Application")
            if app.Presentations.Count == 0: return "No presentation is currently open in PowerPoint."
            if app.SlideShowWindows.Count:
                view = app.SlideShowWindows(1).View
            else:
                pres = app.ActivePresentation
                if action == "start":
                    pres.SlideShowSettings.Run(); return "PowerPoint slide show started."
                if action in ("next", "previous", "first", "last"):
                    pres.SlideShowSettings.Run(); view = app.SlideShowWindows(1).View
                else:
                    return f"PowerPoint is open with '{app.ActivePresentation.Name}', but its slide show is not running. Say start to begin."
            if action == "next": view.Next(); return "Moved to the next slide."
            if action == "previous": view.Previous(); return "Moved to the previous slide."
            if action == "first": view.First(); return "Moved to the first slide."
            if action == "last": view.Last(); return "Moved to the last slide."
            if action == "status": return f"Presentation: {app.ActivePresentation.Name}. Slide {view.CurrentShowPosition} of {app.ActivePresentation.Slides.Count}."
            if action == "start": return "Slide show is already running."
            return "Unknown action. Use start, next, previous, first, last, or status."
        finally:
            pythoncom.CoUninitialize()
    except Exception as exc:
        return f"Sir, Presentation Commander failed: {exc}"
