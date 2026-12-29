"""Serviço que combina o motor heurístico, IA e persistência anonimizada."""

import uuid
from typing import Optional

from app.ai.base import LLMProvider
from app.ai.ollama_provider import OllamaProvider
from app.config import settings
from app.db.repository import AnalysisRepository
from app.heuristic.engine import HeuristicEngine
from app.heuristic.rules_data import RULES_VERSION
from app.schemas.analysis import AnalyzeResponse, ChannelType, EvidenceOut
from app.security.privacy import hash_content_sha256


class RiskService:
    """Orquestra análise heurística determinística, IA opcional e persistência anonimizada."""

    def __init__(
        self,
        ai_provider: Optional[LLMProvider] = None,
        repository: Optional[AnalysisRepository] = None,
    ) -> None:
        self._heuristic = HeuristicEngine()
        self._ai_provider: LLMProvider = ai_provider or OllamaProvider(
            base_url=settings.ollama_base_url,
            model=settings.ollama_model,
            timeout_seconds=settings.ollama_timeout_seconds,
            max_concurrency=settings.ai_max_concurrency,
        )
        self._repository = repository
        if self._repository is not None:
            self._repository.ensure_rule_version(
                RULES_VERSION,
                "Regras heurísticas iniciais de URL e engenharia social.",
            )

    async def analyze(self, content: str, channel: ChannelType) -> AnalyzeResponse:
        """Executa análise passiva e persiste apenas metadados anonimizados."""
        heuristic_result = self._heuristic.analyze(content=content, channel=channel)

        ai_analysis = await self._ai_provider.analyze_context(
            content=content,
            channel=channel,
            risk_level=heuristic_result.risk_level.value,
            evidences=heuristic_result.evidences,
        )

        analysis_id = str(uuid.uuid4())
        if self._repository is not None:
            self._repository.save_anonymized_analysis(
                analysis_id=analysis_id,
                content_hash=hash_content_sha256(content),
                channel=channel,
                risk_level=heuristic_result.risk_level.value,
                score=heuristic_result.score,
                rules_version=heuristic_result.rules_version,
                evidence_codes=[ev.code for ev in heuristic_result.evidences],
                ai_available=ai_analysis.available,
            )

        return AnalyzeResponse(
            analysis_id=analysis_id,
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
