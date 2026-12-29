"""Endpoint principal de análise de risco."""

from fastapi import APIRouter, Request

from app.schemas.analysis import AnalyzeRequest, AnalyzeResponse
from app.services.risk_service import RiskService

router = APIRouter(tags=["analysis"])


@router.post("/analyze", response_model=AnalyzeResponse)
async def analyze_content(payload: AnalyzeRequest, request: Request) -> AnalyzeResponse:
    """Analisa passivamente uma mensagem ou URL e retorna o relatório de risco."""
    risk_service: RiskService = request.app.state.risk_service
    return await risk_service.analyze(
        content=payload.content,
        channel=payload.channel,
    )
