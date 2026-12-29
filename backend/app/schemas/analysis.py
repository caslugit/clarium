"""Esquemas de requisição e resposta para análise de risco."""

from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator

ChannelType = Literal["whatsapp", "sms", "email", "url", "message"]


class AnalyzeRequest(BaseModel):
    """Payload de entrada validado para análise passiva."""

    content: str = Field(
        ...,
        min_length=1,
        max_length=5000,
        description="Mensagem suspeita ou URL para análise passiva.",
    )
    channel: ChannelType = Field(
        default="message",
        description="Canal de origem informado pelo usuário.",
    )

    @field_validator("content")
    @classmethod
    def content_must_not_be_blank(cls, value: str) -> str:
        stripped = value.strip()
        if not stripped:
            raise ValueError("O conteúdo para análise não pode estar vazio.")
        return stripped


class EvidenceOut(BaseModel):
    """Indício detectado pelo motor heurístico."""

    code: str
    category: str
    title: str
    description: str
    weight: int
    sample: str = ""


class AIAnalysisOut(BaseModel):
    """Bloco de análise contextual por IA (com degradação graciosa)."""

    available: bool
    provider: Optional[str] = None
    model: Optional[str] = None
    summary: Optional[str] = None
    manipulation_tactics: List[str] = Field(default_factory=list)
    guidance: List[str] = Field(default_factory=list)
    unavailable_reason: Optional[str] = None


class AnalyzeResponse(BaseModel):
    """Relatório completo retornado ao frontend."""

    analysis_id: str
    channel: ChannelType
    risk_level: str
    score: int
    rules_version: str
    evidences: List[EvidenceOut]
    extracted_urls: List[str]
    limitations: List[str]
    recommendations: List[str]
    ai_analysis: AIAnalysisOut
