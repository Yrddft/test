"""Meeting Intelligence: transcribe a user-selected audio file and summarize it."""
from pathlib import Path

PLUGIN = {
    "name": "meeting_intelligence",
    "description": "Transcribe a meeting recording supplied by the user using the optional faster-whisper package, or summarize a supplied transcript using JARVIS's configured model. It does not continuously record the microphone.",
    "parameters": {"type": "OBJECT", "properties": {
        "action": {"type": "STRING", "description": "transcribe or summarize"},
        "audio_path": {"type": "STRING", "description": "Path to an audio recording for transcription"},
        "transcript": {"type": "STRING", "description": "Meeting transcript to summarize"},
        "language": {"type": "STRING", "description": "Optional language code such as en"},
    }, "required": ["action"]}
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    p = parameters if isinstance(parameters, dict) else {}
    try:
        action = str(p.get("action", "")).lower()
        if action == "transcribe":
            path = Path(str(p.get("audio_path", "")).strip()).expanduser()
            if not path.is_file(): return "Sir, provide the full path to an existing audio recording."
            if path.stat().st_size > 500 * 1024 * 1024: return "Recording exceeds the 500 MB safety limit."
            try:
                from faster_whisper import WhisperModel
            except ImportError:
                return "Transcription needs faster-whisper. Install it in JARVIS's Python with: python -m pip install faster-whisper"
            model = WhisperModel("small", device="cpu", compute_type="int8")
            segments, info = model.transcribe(str(path), language=(str(p.get("language") or "").strip() or None), vad_filter=True)
            lines = [f"[{s.start:0.1f}-{s.end:0.1f}] {s.text.strip()}" for s in segments]
            transcript = "\n".join(lines)
            if not transcript: return "No speech was detected in that recording."
            out = path.with_name(path.stem + "_transcript.txt")
            out.write_text(transcript, encoding="utf-8")
            return f"Transcription complete ({info.language}, {info.duration:.0f}s). Saved: {out}\n\n{transcript[:6500]}"
        if action == "summarize":
            transcript = str(p.get("transcript", "")).strip()
            if not transcript: return "Provide the transcript text to summarize."
            if len(transcript) > 80_000: return "Transcript is too long for one request; split it into smaller sections."
            from core import gemini
            result = gemini.text("Summarize this meeting transcript. Return: overview, decisions, action items (owner and deadline only when stated), open questions. Do not invent details.\n\n" + transcript, tier=gemini.SMART, timeout_ms=60000)
            return result or "The configured model did not return a meeting summary."
        return "Unknown action. Use transcribe or summarize."
    except Exception as exc:
        return f"Sir, Meeting Intelligence failed: {exc}"
