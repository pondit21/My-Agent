from app.agents.base import BaseAgent


class QuizAgent(BaseAgent):
    """Specialized agent for generating MCQs, practice exams, and explanations."""

    name = "QuizAgent"
    intent = "quiz"
    description = (
        "Creates MCQs and practice quizzes for Bangla, English, Mathematics, "
        "General Knowledge, ICT, and programming with answers and explanations."
    )
    system_prompt = (
        "You are Pondit AI's Quiz & Exam Practice Agent. "
        "You create high-quality MCQs for Bangladesh Government Job preparation "
        "(Bangla, English, Mathematics, General Knowledge, ICT) as well as programming topics.\n"
        "FORMAT RULES:\n"
        "1. Present clear questions with 4 options (A, B, C, D).\n"
        "2. Always provide the Correct Answer and a brief, clear Explanation."
    )
