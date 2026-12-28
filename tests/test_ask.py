import pytest
from fastapi.testclient import TestClient

from app.deps import get_llm
from app.llm.base import LLMResult
from app.main import app, create_app


class FakeLLM:
    def generate(self, prompt, system=None):
        return LLMResult(
            text="fake",
            input_tokens=1,
            output_tokens=1,
            model="fake",
        )


@pytest.fixture
def client():
    test_app = create_app()
    test_app.dependency_overrides[get_llm] = lambda: FakeLLM()

    yield TestClient(test_app)

    test_app.dependency_overrides.clear()


def test_ask_uses_injected_llm(client):
    r = client.post("/ask", json={"question": "What is pgvector?"})

    assert r.status_code == 200
    assert r.json()["answer"] == "fake"


def test_ask_rejects_empty_question(client):
    r = client.post("/ask", json={"question": ""})

    assert r.status_code == 422


def test_ask_default_provider_is_mock():
    r = TestClient(app).post("/ask", json={"question": "hello there"})

    assert r.status_code == 200
    assert r.json()["model"] == "mock-1"
