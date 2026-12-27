from app.llm.mock import MockProvider


def test_mock_is_deterministic():
    p = MockProvider()

    assert p.generate("hello world") == p.generate("hello world")


def test_mock_counts_tokens():
    r = MockProvider().generate("one two three")

    assert r.input_tokens == 3
    assert r.output_tokens > 0
    assert r.model == "mock-1"
