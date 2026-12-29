"""Endpoint de verificação de saúde da API e disponibilidade da IA local."""

from fastapi import APIRouter

from app.ai.ollama_provider import OllamaProvider
from app.config import settings
from app.heuristic.rules_data import RULES_VERSION

router = APIRouter(tags=["health"])
_health_ai_provider = OllamaProvider(
    base_url=settings.ollama_base_url,
    model=settings.ollama_model,
    timeout_seconds=1.5,
    max_concurrency=1,
)


@router.get("/health")
async def health_check() -> dict:
    """Retorna status operacional e disponibilidade atual do Ollama local."""
    ai_available = await _health_ai_provider.is_available()
    return {
        "status": "ok",
        "rules_version": RULES_VERSION,
        "ai_available": ai_available,
    }
