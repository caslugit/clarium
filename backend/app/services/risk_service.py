"""Serviço que combina o motor heurístico e o provedor de IA (com degradação graciosa)."""

import uuid
from typing import Optional

from app.ai.base import LLMProvider
from app.ai.ollama_provider import OllamaProvider
from app.config import settings
from app.heuristic.engine import HeuristicEngine
from app.schemas.analysis import AnalyzeResponse, ChannelType, EvidenceOut


class RiskService:
    """Orquestra análise heurística determinística e enriquecimento opcional por IA."""

    def __init__(self, ai_provider: Optional[LLMProvider] = None) -> None:
        self._heuristic = HeuristicEngine()
        self._ai_provider: LLMProvider = ai_provider or OllamaProvider(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
            timeout_seconds=settings.ollama_timeout_seconds,
            max_concurrency=settings.ai_max_concurrency,
        )

    async def analyze(self, content: str, channel: ChannelType) -> AnalyzeResponse:
        """Executa análise passiva e retorna relatório estruturado."""
        heuristic_result = self._heuristic.analyze(content=content, channel=channel)

        ai_analysis = await self._ai_provider.analyze_context(
            content=content,
            channel=channel,
            risk_level=heuristic_result.risk_level.value,
            evidences=heuristic_result.evidences,
        )

        return AnalyzeResponse(
            analysis_id=str(uuid.uuid4()),
            channel=channel,
            risk_level=heuristic_result.risk_level.value,
            score=heuristic_result.score,
            rules_version=heuristic_result.rules_version,
            evidences=[
                EvidenceOut(
                    code=ev.code,
                    category=ev.category,
                    title=ev.title,
                    description=ev.description,
                    weight=ev.weight,
                    sample=ev.sample,
                )
                for ev in heuristic_result.evidences
            ],
            extracted_urls=heuristic_result.extracted_urls,
            limitations=heuristic_result.limitations,
            recommendations=heuristic_result.recommendations,
            ai_analysis=ai_analysis,
        )
