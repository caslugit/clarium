"""Isola a suíte da disponibilidade e da velocidade do Ollama instalado."""
import httpx
import pytest

from app.ai.ollama_provider import OllamaProvider


@pytest.fixture(autouse=True)
def isolate_default_ollama(monkeypatch):
    def offline(request):
        return httpx.Response(503, request=request)

    def offline_provider(**kwargs):
        return OllamaProvider(**kwargs, transport=httpx.MockTransport(offline))

    monkeypatch.setattr("app.services.risk_service.OllamaProvider", offline_provider)
    monkeypatch.setattr(
        "app.api.routes_health._health_ai_provider",
        OllamaProvider("http://127.0.0.1:11434", "test", transport=httpx.MockTransport(offline)),
    )
