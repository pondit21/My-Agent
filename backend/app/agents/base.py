from dataclasses import dataclass, field
from typing import Optional

from app.services.llm_service import LLMService


@dataclass
class AgentContext:
    """Input context passed to any specialized agent."""

    message: str
    language: str = "bn"
    provider: str = "auto"
    history: list[dict[str, str]] = field(default_factory=list)
    document_text: Optional[str] = None
    is_voice: bool = False


@dataclass
class AgentResult:
    """Standardized output returned by any specialized agent."""

    reply: str
    agent_name: str
    intent: str
    provider_used: str
    model_used: str


class BaseAgent:
    """Base class for all specialized Pondit AI agents."""

    name: str = "BaseAgent"
    intent: str = "general"
    description: str = "Base AI agent"
    system_prompt: str = "You are a helpful AI assistant."

    def build_system_prompt(self, context: AgentContext) -> str:
        """Build the final system prompt including language instruction."""
        lang_rule = (
            "Respond clearly in Bangla (with English technical terms where helpful)."
            if context.language == "bn"
            else "Respond clearly in English."
        )
        return f"{self.system_prompt}\n\nLanguage Instruction: {lang_rule}"

    def build_user_prompt(self, context: AgentContext) -> str:
        """Prepare the user prompt, attaching extracted document text if present."""
        if context.document_text:
            return (
                f"Document Content:\n\"\"\"\n{context.document_text}\n\"\"\"\n\n"
                f"User Question: {context.message}"
            )
        return context.message

    def run(self, context: AgentContext, llm_service: LLMService) -> AgentResult:
        """Execute the agent using the configured LLMService."""
        llm_result = llm_service.generate_response(
            prompt=self.build_user_prompt(context),
            system_prompt=self.build_system_prompt(context),
            provider=context.provider,
            history=context.history,
        )
        return AgentResult(
            reply=llm_result.text,
            agent_name=self.name,
            intent=self.intent,
            provider_used=llm_result.provider,
            model_used=llm_result.model,
        )
