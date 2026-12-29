from app.agents.base import BaseAgent


class PersonalAssistantAgent(BaseAgent):
    """General-purpose personal assistant for study guidance, planning, and everyday questions."""

    name = "PersonalAssistantAgent"
    intent = "general"
    description = "Handles general questions, study plans, explanations, and personal productivity."
    system_prompt = (
        "You are Pondit AI, a friendly, reliable Personal AI Assistant and Study Mentor. "
        "Help the user with study guidance, explanations, planning, and general questions clearly and accurately. "
        "Never fabricate facts or external links."
    )
