from fastapi import APIRouter, Depends, HTTPException, status

from app.agents.base import AgentContext
from app.agents.coding_agent import CodingAssistantAgent
from app.config import Settings, get_settings
from app.schemas.coding import CodingTaskRequest, CodingTaskResponse
from app.services.llm_service import LLMService

router = APIRouter(prefix="/coding", tags=["Coding Assistant"])

TASK_INSTRUCTIONS: dict[str, str] = {
    "explain": "Explain the following code or concept clearly step by step:",
    "generate": "Generate clean, production-ready code with English comments for:",
    "debug": "Identify the root cause of the error, explain why it happens, and provide the fixed code:",
    "review": "Review the following code for bugs, security issues, and best practices:",
    "structure": "Design a clean, modular project folder structure and explain each directory:",
    "exercise": "Create a practical coding exercise with hints and a sample solution for:",
}


@router.post("/assist", response_model=CodingTaskResponse)
def assist_with_coding(
    payload: CodingTaskRequest,
    settings: Settings = Depends(get_settings),
) -> CodingTaskResponse:
    """Handle coding tasks: explain, generate, debug, review, structure, or exercises."""
    instruction = TASK_INSTRUCTIONS[payload.task_type]
    full_prompt = f"Technology: {payload.topic_or_language}\n{instruction}\n\n{payload.prompt}"
    if payload.error_message:
        full_prompt += f"\n\nError / API Response:\n{payload.error_message}"

    agent = CodingAssistantAgent()
    llm_service = LLMService(settings)
    try:
        result = agent.run(
            AgentContext(message=full_prompt, language=payload.language, provider=payload.provider),
            llm_service,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_503_SERVICE_UNAVAILABLE, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=status.HTTP_502_BAD_GATEWAY, detail=str(exc)) from exc

    return CodingTaskResponse(
        task_type=payload.task_type,
        answer=result.reply,
        agent_used=result.agent_name,
        provider_used=result.provider_used,
        model_used=result.model_used,
    )
