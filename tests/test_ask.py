from unittest.mock import create_autospec

import pytest
from fastapi.testclient import TestClient

from app.deps import get_llm
from app.llm.base import LLMProvider, LLMResult
from app.main import create_app


@pytest.fixture
def test_app():
    return create_app()


@pytest.fixture
def mock_llm():
    llm = create_autospec(
        LLMProvider,
        instance=True,
        spec_set=True,
    )

    llm.generate.return_value = LLMResult(
        text="fake",
        input_tokens=1,
        output_tokens=1,
        model="fake",
    )

    return llm


@pytest.fixture
def client(test_app, mock_llm):
    test_app.dependency_overrides[get_llm] = lambda: mock_llm

    with TestClient(test_app) as test_client:
        yield test_client


def test_ask_uses_injected_llm(client, mock_llm):
    r = client.post("/v1/ask", json={"question": "What is pgvector?"})

    assert r.status_code == 200
    assert r.json()["answer"] == "fake"

    mock_llm.generate.assert_called_once_with("What is pgvector?")


def test_ask_rejects_empty_question(client, mock_llm):
    r = client.post("/v1/ask", json={"question": ""})

    assert r.status_code == 422

    mock_llm.generate.assert_not_called()


def test_ask_default_provider_is_mock(test_app):
    with TestClient(test_app) as client:
        r = client.post("/v1/ask", json={"question": "hello there"})

    assert r.status_code == 200
    assert r.json()["model"] == "mock-1"
