import requests

from modules.rag.llm import OllamaLLM


def test_unavailable_ollama_is_reported(monkeypatch):
    def unavailable(*args, **kwargs):
        raise requests.ConnectionError("connection refused")

    monkeypatch.setattr(requests, "get", unavailable)
    reachable, message = OllamaLLM().check_installation()
    assert not reachable
    assert "Ollama is unavailable" in message


def test_installed_ollama_model_detection(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"models": [{"name": "llama3.2:latest"}, {"name": "mistral:latest"}]}

    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: FakeResponse())
    ollama = OllamaLLM("llama3.2")
    available, models = ollama.check_model_available()
    assert available
    assert "mistral:latest" in models


def test_missing_ollama_model_is_reported(monkeypatch):
    class FakeResponse:
        def raise_for_status(self):
            pass

        def json(self):
            return {"models": []}

    monkeypatch.setattr(requests, "get", lambda *args, **kwargs: FakeResponse())
    available, models = OllamaLLM("model-not-installed").check_model_available()
    assert not available
    assert models == []
