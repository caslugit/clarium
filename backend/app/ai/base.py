"""Interface abstrata para provedores de IA (permite troca futura sem alterar o core)."""

from abc import ABC, abstractmethod
from typing import Sequence

from app.heuristic.models import Evidence
from app.schemas.analysis import AIAnalysisOut, ChannelType


class LLMProvider(ABC):
    """Contrato que qualquer provedor de IA (Ollama, servidor remoto, etc.) deve implementar."""

    @abstractmethod
    async def is_available(self) -> bool:
        """Verifica se o provedor de IA está acessível no momento."""

    @abstractmethod
    async def analyze_context(
        self,
        content: str,
        channel: ChannelType,
        risk_level: str,
        evidences: Sequence[Evidence],
    ) -> AIAnalysisOut:
        """Complementa a análise heurística com explicação contextual em linguagem simples."""
