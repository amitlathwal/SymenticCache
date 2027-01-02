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
    provider = create_autospec(LLMProvider, instance=True, spec_set=True)

    provider.generate.return_value = LLMResult(
        text="fake",
        input_tokens=1,
        output_tokens=1,
        model="fake",
    )

    return provider


@pytest.fixture
def client(test_app, mock_llm):
    test_app.dependency_overrides[get_llm] = lambda: mock_llm

    try:
        with TestClient(test_app) as test_client:
            yield test_client
    finally:
        test_app.dependency_overrides.clear()
