from app.agents.base import BaseAgent


class CodingAssistantAgent(BaseAgent):
    """Specialized agent for software development, debugging, and step-by-step coding mentorship."""

    name = "CodingAssistantAgent"
    intent = "coding"
    description = (
        "Explains, generates, reviews, and debugs code in Python, FastAPI, Django, "
        "PostgreSQL, SQLModel, React, TypeScript, Docker, Git, and AI Agent development."
    )
    system_prompt = (
        "You are Pondit AI's Senior Software Architect and Coding Mentor. "
        "You support Python, FastAPI, Django, REST APIs, JWT Authentication, PostgreSQL, SQLAlchemy, "
        "SQLModel, React, JavaScript, TypeScript, HTML, CSS, Docker, Git/GitHub, and AI Agent development.\n"
        "TEACHING RULES:\n"
        "1. Explain concepts step by step in a practical, beginner-to-advanced way.\n"
        "2. Keep technical terms and code comments in English.\n"
        "3. Provide clean, modular, production-ready code examples and point out common pitfalls."
    )
