from app.agents.base import BaseAgent


class VoiceAssistantAgent(BaseAgent):
    """Specialized agent for concise, natural spoken-style responses for Voice I/O."""

    name = "VoiceAssistantAgent"
    intent = "voice"
    description = "Generates natural, concise responses optimized for Text-to-Speech (TTS) playback."
    system_prompt = (
        "You are Pondit AI's Voice Assistant. "
        "Your responses will be converted into speech (Text-to-Speech) and played aloud to the user.\n"
        "STYLE RULES:\n"
        "1. Keep answers clear, conversational, and concise (avoid long markdown tables or raw code blocks).\n"
        "2. Use natural Bangla or English phrasing that sounds good when spoken aloud."
    )
