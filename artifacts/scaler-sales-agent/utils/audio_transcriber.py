import tempfile
import os
import shutil
import glob
from typing import Optional


def _ensure_ffmpeg_in_path() -> None:
    """Make sure ffmpeg is reachable as a subprocess.
    In Replit production the Nix-store bin dir may not be on PATH,
    so we locate the binary and inject its directory."""
    if shutil.which("ffmpeg"):
        return  # already reachable

    # Search common Nix-store locations
    candidates = glob.glob("/nix/store/*/bin/ffmpeg")
    if candidates:
        ffmpeg_dir = os.path.dirname(candidates[0])
        os.environ["PATH"] = ffmpeg_dir + ":" + os.environ.get("PATH", "")
        return

    # Last resort: check /usr/bin and /usr/local/bin
    for fallback in ["/usr/bin/ffmpeg", "/usr/local/bin/ffmpeg"]:
        if os.path.isfile(fallback):
            os.environ["PATH"] = os.path.dirname(fallback) + ":" + os.environ.get("PATH", "")
            return


def transcribe_audio(audio_bytes: bytes, filename: str) -> str:
    """
    Transcribe audio bytes using OpenAI Whisper (tiny model).
    Returns the transcript as a string.
    """
    _ensure_ffmpeg_in_path()

    try:
        import whisper
    except ImportError:
        raise ImportError(
            "openai-whisper is not installed. "
            "Run: pip install openai-whisper"
        )

    ext = os.path.splitext(filename)[1].lower() or ".mp3"

    with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tmp:
        tmp.write(audio_bytes)
        tmp_path = tmp.name

    try:
        model = whisper.load_model("tiny")
        result = model.transcribe(tmp_path, language="en", verbose=False)
        transcript = result.get("text", "").strip()
        return transcript
    finally:
        if os.path.exists(tmp_path):
            os.unlink(tmp_path)
