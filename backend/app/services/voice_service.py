import io
from gtts import gTTS
from openai import OpenAI


def transcribe_audio(audio_bytes: bytes, filename: str, openai_api_key: str) -> str:
    """Convert speech audio (Bangla or English) to text using OpenAI Whisper."""
    if not openai_api_key.strip():
        raise ValueError("OPENAI_API_KEY is required for Speech-to-Text (Whisper).")

    client = OpenAI(api_key=openai_api_key)
    audio_file = io.BytesIO(audio_bytes)
    audio_file.name = filename or "audio.webm"

    transcript = client.audio.transcriptions.create(
        model="whisper-1",
        file=audio_file,
    )
    return (transcript.text or "").strip()


def synthesize_speech(text: str, language: str = "bn") -> bytes:
    """Convert text into MP3 speech bytes using gTTS (supports Bangla 'bn' and English 'en')."""
    lang_code = "bn" if language == "bn" else "en"
    tts = gTTS(text=text, lang=lang_code, slow=False)
    buffer = io.BytesIO()
    tts.write_to_fp(buffer)
    buffer.seek(0)
    return buffer.read()
