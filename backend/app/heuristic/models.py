"""Modelos de dados do motor heurístico (independentes de frameworks externos)."""

from dataclasses import dataclass, field
from enum import Enum
from typing import List


class RiskLevel(str, Enum):
    """Faixas de risco baseadas em indícios acumulados."""

    LOW = "baixo"
    MODERATE = "moderado"
    HIGH = "alto"
    CRITICAL = "critico"


@dataclass(frozen=True)
class Evidence:
    """Representa um indício detectado pelo motor heurístico (não prova definitiva)."""

    code: str
    category: str
    title: str
    description: str
    weight: int
    sample: str = ""


@dataclass(frozen=True)
class HeuristicResult:
    """Resultado consolidado da análise heurística passiva."""

    score: int
    risk_level: RiskLevel
    rules_version: str
    evidences: List[Evidence] = field(default_factory=list)
    extracted_urls: List[str] = field(default_factory=list)
    limitations: List[str] = field(default_factory=list)
    recommendations: List[str] = field(default_factory=list)
