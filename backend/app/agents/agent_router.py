from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.agents.coding_agent import CodingAssistantAgent
from app.agents.document_agent import DocumentReaderAgent
from app.agents.government_job_agent import GovernmentJobAgent
from app.agents.personal_agent import PersonalAssistantAgent
from app.agents.quiz_agent import QuizAgent
from app.agents.voice_agent import VoiceAssistantAgent
from app.services.llm_service import LLMService


class AgentRouter:
    """Central router that detects user intent and dispatches to the right specialized agent."""

    _GOVT_JOB_KEYWORDS = (
        "job", "circular", "govt", "government", "teletalk", "ssc", "hsc", "diploma",
        "grade 16", "grade 20", "bcs", "চাকরি", "সার্কুলার", "সরকারি", "নিয়োগ", "আবেদন", "গ্রেড",
    )
    _QUIZ_KEYWORDS = (
        "quiz", "mcq", "test me", "exam practice", "mock test", "কুইজ", "এমসিকিউ", "পরীক্ষা", "প্রশ্ন দাও",
    )
    _CODING_KEYWORDS = (
        "python", "fastapi", "django", "react", "typescript", "javascript", "sql", "postgres",
        "postgresql", "docker", "git", "api", "jwt", "bug", "error", "code", "debug", "function",
        "html", "css", "কোড", "প্রোগ্রামিং", "এরর", "বাগ",
    )
    _DOCUMENT_KEYWORDS = (
        "pdf", "docx", "document", "summarize", "ocr", "uploaded file", "ডকুমেন্ট", "সারাংশ", "পিডিএফ",
    )

    def __init__(self, llm_service: LLMService) -> None:
        self.llm_service = llm_service
        self.agents: dict[str, BaseAgent] = {
            "government_job": GovernmentJobAgent(),
            "coding": CodingAssistantAgent(),
            "document_reader": DocumentReaderAgent(),
            "voice": VoiceAssistantAgent(),
            "quiz": QuizAgent(),
            "general": PersonalAssistantAgent(),
        }

    def list_agents(self) -> list[dict[str, str]]:
        """Return metadata for all registered specialized agents."""
        return [
            {
                "name": agent.name,
                "intent": agent.intent,
                "description": agent.description,
            }
            for agent in self.agents.values()
        ]

    def detect_intent(self, context: AgentContext) -> str:
        """Detect the most appropriate agent intent from context and message keywords."""
        if context.document_text is not None:
            return "document_reader"
        if context.is_voice:
            return "voice"

        text_lower = context.message.lower()

        if any(kw in text_lower for kw in self._QUIZ_KEYWORDS):
            return "quiz"
        if any(kw in text_lower for kw in self._GOVT_JOB_KEYWORDS):
            return "government_job"
        if any(kw in text_lower for kw in self._CODING_KEYWORDS):
            return "coding"
        if any(kw in text_lower for kw in self._DOCUMENT_KEYWORDS):
            return "document_reader"

        return "general"

    def route(self, context: AgentContext) -> AgentResult:
        """Route the user's request to the selected specialized agent and execute it."""
        intent = self.detect_intent(context)
        agent = self.agents.get(intent, self.agents["general"])
        return agent.run(context, self.llm_service)
