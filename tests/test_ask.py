from fastapi.testclient import TestClient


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
