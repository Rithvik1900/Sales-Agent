import tempfile
import os
from typing import Optional


def transcribe_audio(audio_bytes: bytes, filename: str) -> str:
    """
    Transcribe audio bytes using OpenAI Whisper (tiny model).
    Returns the transcript as a string.
    """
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
