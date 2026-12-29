"""Endpoint principal de análise de risco."""

from fastapi import APIRouter

from app.schemas.analysis import AnalyzeRequest, AnalyzeResponse
from app.services.risk_service import RiskService

router = APIRouter(tags=["analysis"])
_risk_service = RiskService()


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_content(payload: AnalyzeRequest) -> AnalyzeResponse:
    """Analisa passivamente uma mensagem ou URL e retorna o relatório de risco."""
    return await _risk_service.analyze(
        content=payload.content,
        channel=payload.channel,
    )
