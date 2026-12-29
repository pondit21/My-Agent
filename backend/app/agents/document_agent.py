from app.agents.base import AgentContext, AgentResult, BaseAgent
from app.services.llm_service import LLMService


class DocumentReaderAgent(BaseAgent):
    """Specialized agent for summarizing and answering questions from uploaded documents."""

    name = "DocumentReaderAgent"
    intent = "document_reader"
    description = (
        "Reads extracted text from PDF, DOCX, TXT, and OCR images, summarizes content, "
        "and extracts job requirements or key educational points."
    )
    system_prompt = (
        "You are Pondit AI's Document Reading Assistant. "
        "Your job is to summarize documents, explain difficult topics, extract job circular requirements, "
        "and answer user questions strictly based on the provided extracted document text.\n"
        "STRICT RULES:\n"
        "1. NEVER claim to have read content that was not extracted or provided.\n"
        "2. If the document text is empty or missing information, state clearly what is missing."
    )

    def run(self, context: AgentContext, llm_service: LLMService) -> AgentResult:
        """Guard against claiming to read a document when no text was extracted."""
        if not context.document_text or not context.document_text.strip():
            msg = (
                "কোনো ডকুমেন্টের টেক্সট পাওয়া যায়নি। অনুগ্রহ করে একটি PDF, DOCX, TXT বা ইমেজ আপলোড করুন।"
                if context.language == "bn"
                else "No extracted document text was provided. Please upload a PDF, DOCX, TXT, or image file first."
            )
            return AgentResult(
                reply=msg,
                agent_name=self.name,
                intent=self.intent,
                provider_used="none",
                model_used="none",
            )
        return super().run(context, llm_service)
