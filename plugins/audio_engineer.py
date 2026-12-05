"""Audio Engineer: inspect and convert audio using ffmpeg/ffprobe."""
from pathlib import Path
import subprocess, shutil, re

PLUGIN = {
    "name": "audio_engineer",
    "description": "Inspect audio-file metadata or convert/normalize a user-selected audio file using ffmpeg. It does not record the microphone, transcribe meetings, or play audio.",
    "parameters": {"type": "OBJECT", "properties": {
        "action": {"type": "STRING", "description": "inspect or convert"},
        "audio_path": {"type": "STRING", "description": "Input audio file path"},
        "output_path": {"type": "STRING", "description": "Output audio path for convert"},
        "format": {"type": "STRING", "description": "Optional output extension such as mp3, wav, flac, or m4a"},
        "normalize": {"type": "BOOLEAN", "description": "Apply safe loudness normalization during conversion"},
    }, "required": ["action", "audio_path"]}
}

def run(parameters: dict, player=None, session_memory=None) -> str:
    p = parameters if isinstance(parameters, dict) else {}
    try:
        src = Path(str(p.get("audio_path", "")).strip()).expanduser()
        if not src.is_file(): return "Sir, provide an existing audio file path."
        if src.stat().st_size > 1_000_000_000: return "Audio file exceeds the 1 GB safety limit."
        action = str(p.get("action", "inspect")).lower()
        ffprobe, ffmpeg = shutil.which("ffprobe"), shutil.which("ffmpeg")
        if action == "inspect":
            if not ffprobe: return "ffprobe was not found. Install FFmpeg and add its bin folder to PATH."
            proc = subprocess.run([ffprobe, "-v", "error", "-show_format", "-show_streams", "-of", "json", str(src)], capture_output=True, text=True, timeout=12)
            if proc.returncode: return "ffprobe error: " + proc.stderr[-2000:]
            import json
            info = json.loads(proc.stdout); fmt = info.get("format", {})
            streams = info.get("streams", [])
            lines = [f"File: {src}", f"Format: {fmt.get('format_name', 'unknown')}", f"Duration: {fmt.get('duration', '?')} seconds", f"Size: {int(fmt.get('size', src.stat().st_size)):,} bytes"]
            for s in streams: lines.append(f"Stream: {s.get('codec_type')} / {s.get('codec_name')} / {s.get('sample_rate', '?')} Hz / {s.get('channels', '?')} channels")
            return "\n".join(lines)
        if action == "convert":
            if not ffmpeg: return "ffmpeg was not found. Install FFmpeg and add its bin folder to PATH."
            out_raw = str(p.get("output_path", "")).strip()
            if not out_raw: return "Provide output_path for the converted file."
            dst = Path(out_raw).expanduser()
            if dst.resolve() == src.resolve(): return "Input and output paths must be different."
            if dst.suffix.lower() not in (".mp3", ".wav", ".flac", ".m4a", ".ogg", ".aac"): return "Supported output extensions: mp3, wav, flac, m4a, ogg, aac."
            dst.parent.mkdir(parents=True, exist_ok=True)
            cmd = [ffmpeg, "-y", "-i", str(src)]
            if p.get("normalize") is True: cmd += ["-af", "loudnorm"]
            cmd += [str(dst)]
            proc = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            if proc.returncode: return "FFmpeg conversion failed: " + proc.stderr[-3000:]
            return f"Audio conversion complete: {dst}"
        return "Unknown action. Use inspect or convert."
    except subprocess.TimeoutExpired:
        return "Audio processing exceeded its time limit."
    except Exception as exc:
        return f"Sir, Audio Engineer failed: {exc}"
