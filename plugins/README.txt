JARVIS — 10 SEPARATE PLUGINS
================================

Copy the ten .py files into your existing JARVIS plugins folder. Do not copy this
README as a plugin. The files are independent: each has its own PLUGIN metadata
and run() entry point. No changes to main.py, earth.py, or the plugin loader are
required by the plugin interface found in Mark-LVII-enhanced.zip.

FILES
-----
vision_inspector.py          Inspect a user-selected image file; configured-model
                             image description and optional OCR fallback.
code_laboratory.py           Small Python projects under Documents/JARVIS_Lab;
                             syntax-check and time-limited script execution.
network_engineer.py           DNS, ping, route trace, local network information.
meeting_intelligence.py       Transcribe a chosen audio recording or summarize a
                             supplied transcript.
app_compatibility_doctor.py   Check Python imports or executable availability.
document_studio.py            Create TXT, Markdown, CSV, JSON, PDF, and DOCX files.
audio_engineer.py              Inspect/convert audio using FFmpeg.
database_engineer.py           Read-only SQLite inspection/query/integrity and backup.
presentation_commander.py      Control an already-open PowerPoint slideshow.
hardware_workshop.py            Read-only Windows hardware inventory.

OPTIONAL DEPENDENCIES
---------------------
Pillow + pytesseract       Vision OCR fallback (the configured JARVIS model is used
                           for image description when available).
faster-whisper             Meeting transcription.
reportlab                  PDF creation.
python-docx                DOCX creation.
FFmpeg                     Audio inspect/convert (ffmpeg + ffprobe on PATH).
pywin32                    PowerPoint control (Microsoft PowerPoint required).

The following use Python standard library or Windows built-ins: Network Engineer,
Code Laboratory, App Compatibility Doctor, Database Engineer, Hardware Workshop.

SAFETY / SCOPE NOTES
-------------------
- These plugins do not replace existing JARVIS memory, projects, chat, live voice,
  or the Earth plugin.
- Vision Inspector works on a file path supplied by the user; it does not capture
  the live desktop or duplicate JARVIS's live camera/screen interaction.
- Code Laboratory only selects Python files inside Documents/JARVIS_Lab and applies
  a 15-second timeout. This is NOT an OS security sandbox: scripts still run with
  your Windows account permissions. Run only code you trust.
- Database Engineer opens source databases read-only; backup writes only to the
  destination path you provide.
- Hardware Workshop only reads CIM inventory. It does not install drivers or
  modify hardware settings.
- Vision Inspector sends the selected image to JARVIS's configured model provider
  when requesting a visual description. Do not analyze sensitive images unless
  you are comfortable with that provider processing them.
- No plugin silently installs packages or changes system configuration.

USAGE
-----
Ask JARVIS using the feature and the relevant detail. The model decides the
plugin action from each plugin's schema. If it does not call a plugin, check the
plugin manager and the console log for its registered name and schema.

IMPORTANT
---------
These are standalone first implementations. They have been syntax-checked and
checked against the plugin loader's metadata contract, but they have not been
runtime-tested on your Windows computer. Optional dependencies must be installed
into the exact Python interpreter JARVIS uses.
