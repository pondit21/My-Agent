from abc import ABC, abstractmethod
from dataclasses import dataclass
from google import genai
from google.genai import types as genai_types
from openai import OpenAI

from app.config import Settings, get_settings


@dataclass
class LLMResult:
    """Standardized response returned by any LLM provider."""

    text: str
    provider: str
    model: str


class BaseLLMProvider(ABC):
    """Abstract base class for all LLM providers."""

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_prompt: str,
        history: list[dict[str, str]] | None = None,
    ) -> LLMResult:
        """Generate a text completion from the provider."""


class OpenAIProvider(BaseLLMProvider):
    """OpenAI Chat Completions provider."""

    def __init__(self, api_key: str, model: str) -> None:
        self.client = OpenAI(api_key=api_key)
        self.model = model

    def generate(
        self,
        prompt: str,
        system_prompt: str,
        history: list[dict[str, str]] | None = None,
    ) -> LLMResult:
        messages: list[dict[str, str]] = [{"role": "system", "content": system_prompt}]
        if history:
            messages.extend(history)
        messages.append({"role": "user", "content": prompt})

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,  # type: ignore[arg-type]
            temperature=0.4,
        )
        content = response.choices[0].message.content or ""
        return LLMResult(text=content.strip(), provider="openai", model=self.model)


class GeminiProvider(BaseLLMProvider):
    """Google Gemini provider using the official google-genai SDK."""

    def __init__(self, api_key: str, model: str) -> None:
        self.client = genai.Client(api_key=api_key)
        self.model = model

    def generate(
        self,
        prompt: str,
        system_prompt: str,
        history: list[dict[str, str]] | None = None,
    ) -> LLMResult:
        contents: list[str] = []
        if history:
            for item in history:
                role_label = "User" if item.get("role") == "user" else "Assistant"
                contents.append(f"{role_label}: {item.get('content', '')}")
        contents.append(prompt)

        response = self.client.models.generate_content(
            model=self.model,
            contents="\n".join(contents),
            config=genai_types.GenerateContentConfig(
                system_instruction=system_prompt,
                temperature=0.4,
            ),
        )
        return LLMResult(
            text=(response.text or "").strip(),
            provider="gemini",
            model=self.model,
        )


class LLMService:
    """Factory and switcher for OpenAI and Google Gemini providers."""

    def __init__(self, settings: Settings | None = None) -> None:
        self.settings = settings or get_settings()

    def get_available_providers(self) -> dict[str, bool]:
        """Return which LLM providers have API keys configured (without exposing keys)."""
        return {
            "openai": bool(self.settings.OPENAI_API_KEY.strip()),
            "gemini": bool(self.settings.GEMINI_API_KEY.strip()),
        }

    def resolve_provider_name(self, requested: str = "auto") -> str:
        """Pick the requested provider or fall back to DEFAULT_LLM_PROVIDER."""
        if requested in ("openai", "gemini"):
            return requested
        default_provider = self.settings.DEFAULT_LLM_PROVIDER.lower()
        return default_provider if default_provider in ("openai", "gemini") else "gemini"

    def generate_response(
        self,
        prompt: str,
        system_prompt: str,
        provider: str = "auto",
        history: list[dict[str, str]] | None = None,
    ) -> LLMResult:
        """Route the prompt to the selected LLM provider and return an LLMResult."""
        chosen = self.resolve_provider_name(provider)

        if chosen == "openai":
            if not self.settings.OPENAI_API_KEY.strip():
                raise ValueError("OPENAI_API_KEY is not configured in .env.")
            client: BaseLLMProvider = OpenAIProvider(
                api_key=self.settings.OPENAI_API_KEY,
                model=self.settings.OPENAI_MODEL,
            )
            return client.generate(prompt=prompt, system_prompt=system_prompt, history=history)

        if not self.settings.GEMINI_API_KEY.strip():
            raise ValueError("GEMINI_API_KEY is not configured in .env.")
        client = GeminiProvider(
            api_key=self.settings.GEMINI_API_KEY,
            model=self.settings.GEMINI_MODEL,
        )
        return client.generate(prompt=prompt, system_prompt=system_prompt, history=history)
