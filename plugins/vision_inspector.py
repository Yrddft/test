"""Vision Inspector: inspect user-selected image files; does not capture/control the live desktop."""
from pathlib import Path
import mimetypes

PLUGIN = {
    "name": "vision_inspector",
    "description": "Inspect a user-provided image or screenshot file: describe its visual contents with JARVIS's configured model when available, extract visible text with OCR when installed, and report image metadata. This does not capture the live screen or control windows.",
    "parameters": {"type": "OBJECT", "properties": {
        "action": {"type": "STRING", "description": "inspect_image or image_info"},
        "image_path": {"type": "STRING", "description": "Full path to an image file supplied by the user"},
        "question": {"type": "STRING", "description": "Optional question about the image"},
    }, "required": ["action", "image_path"]}
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    p = parameters if isinstance(parameters, dict) else {}
    action = str(p.get("action", "inspect_image")).lower()
    path = Path(str(p.get("image_path", "")).strip()).expanduser()
    if not str(path) or not path.is_file():
        return "Sir, provide the full path to an existing image file."
    try:
        data = path.read_bytes()
        if len(data) > 20 * 1024 * 1024:
            return "Sir, that image is over the 20 MB safety limit. Please use a smaller copy."
        mime = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        if not mime.startswith("image/"):
            return "Sir, Vision Inspector accepts image files only."
        try:
            from PIL import Image
            import io
            with Image.open(io.BytesIO(data)) as im:
                meta = f"Image: {path.name}; format: {im.format}; size: {im.width}x{im.height}; mode: {im.mode}; {len(data):,} bytes."
        except ImportError:
            meta = f"Image: {path.name}; type: {mime}; {len(data):,} bytes. (Install Pillow for dimensions.)"
        except Exception as exc:
            return f"Sir, I couldn't decode that image: {exc}"
        if action == "image_info":
            return meta
        question = str(p.get("question", "Describe this image and identify important visible details."))[:1500]
        try:
            from google.genai import types
            from core import gemini
            contents = [types.Content(role="user", parts=[
                types.Part(text=question + "\n\n" + meta),
                types.Part.from_bytes(data=data, mime_type=mime),
            ])]
            answer = gemini.text(contents, tier=gemini.SMART, timeout_ms=60000)
            if answer:
                return meta + "\n\n" + answer
        except Exception as exc:
            model_error = str(exc)
        else:
            model_error = "The configured model returned no description."
        try:
            import pytesseract
            from PIL import Image
            import io
            with Image.open(io.BytesIO(data)) as im:
                text = pytesseract.image_to_string(im).strip()
            if text:
                return meta + "\n\nVisible text (OCR):\n" + text[:8000] + "\n\nVisual description unavailable: " + model_error
        except Exception:
            pass
        return meta + "\n\nI couldn't obtain a visual description. Check the configured model connection; OCR fallback requires Pillow and pytesseract."
    except Exception as exc:
        return f"Sir, Vision Inspector failed: {exc}"
