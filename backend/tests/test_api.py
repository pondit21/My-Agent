from fastapi.testclient import TestClient

from app.agents.agent_router import AgentRouter
from app.agents.base import AgentContext
from app.agents.document_agent import DocumentReaderAgent
from app.core.jwt import create_access_token, decode_token
from app.core.security import hash_password, verify_password
from app.main import app
from app.services.llm_service import LLMService

client = TestClient(app)


def test_root_and_health() -> None:
    root_res = client.get("/")
    assert root_res.status_code == 200
    assert "Pondit AI" in root_res.json()["message"]

    health_res = client.get("/health")
    assert health_res.status_code == 200
    assert health_res.json()["status"] == "healthy"


def test_chat_metadata_endpoints() -> None:
    lang_res = client.get("/api/v1/chat/languages")
    assert lang_res.status_code == 200
    assert len(lang_res.json()["supported_languages"]) == 2

    prov_res = client.get("/api/v1/chat/providers")
    assert prov_res.status_code == 200
    assert "configured_providers" in prov_res.json()

    agents_res = client.get("/api/v1/chat/agents")
    assert agents_res.status_code == 200
    agent_names = [a["name"] for a in agents_res.json()["agents"]]
    assert len(agent_names) == 6
    assert "GovernmentJobAgent" in agent_names
    assert "CodingAssistantAgent" in agent_names


def test_jobs_portals_and_eligibility() -> None:
    portals_res = client.get("/api/v1/jobs/portals")
    assert portals_res.status_code == 200
    assert len(portals_res.json()["official_portals"]) >= 3

    elig_res = client.post(
        "/api/v1/jobs/eligibility-check",
        json={
            "user_education": "hsc",
            "required_education": "ssc",
            "age": 24,
            "max_age_limit": 30,
        },
    )
    assert elig_res.status_code == 200
    assert elig_res.json()["is_eligible"] is True

    inelig_res = client.post(
        "/api/v1/jobs/eligibility-check",
        json={
            "user_education": "ssc",
            "required_education": "bachelor",
            "age": 35,
            "max_age_limit": 30,
        },
    )
    assert inelig_res.status_code == 200
    assert inelig_res.json()["is_eligible"] is False


def test_agent_router_intents_and_document_guard() -> None:
    router = AgentRouter(LLMService())
    assert router.detect_intent(AgentContext(message="সরকারি চাকরির সার্কুলার")) == "government_job"
    assert router.detect_intent(AgentContext(message="Debug this FastAPI error")) == "coding"
    assert router.detect_intent(AgentContext(message="ICT MCQ দাও")) == "quiz"
    assert router.detect_intent(AgentContext(message="Summarize", document_text="Sample")) == "document_reader"
    assert router.detect_intent(AgentContext(message="Hello", is_voice=True)) == "voice"
    assert router.detect_intent(AgentContext(message="Good morning")) == "general"

    doc_agent = DocumentReaderAgent()
    res = doc_agent.run(AgentContext(message="Summarize", language="en", document_text=""), LLMService())
    assert "No extracted document text" in res.reply


def test_password_hashing_and_jwt() -> None:
    hashed = hash_password("SecurePass123!")
    assert verify_password("SecurePass123!", hashed) is True
    assert verify_password("WrongPass", hashed) is False

    token = create_access_token(subject="42", role="admin")
    decoded = decode_token(token)
    assert decoded["sub"] == "42"
    assert decoded["role"] == "admin"
    assert decoded["type"] == "access"
