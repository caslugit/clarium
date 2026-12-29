"""Endpoint de coleta voluntária de feedback (sem aprendizado automático)."""

from fastapi import APIRouter, HTTPException, Request

from app.db.repository import AnalysisRepository
from app.schemas.feedback import FeedbackRequest, FeedbackResponse

router = APIRouter(tags=["feedback"])


@router.post("/feedback", response_model=FeedbackResponse, status_code=201)
async def submit_feedback(payload: FeedbackRequest, request: Request) -> FeedbackResponse:
    """Registra feedback para curadoria humana posterior."""
    repo: AnalysisRepository = request.app.state.repository
    if not repo.analysis_exists(payload.analysis_id):
        raise HTTPException(
            status_code=404,
            detail="Registro de análise não encontrado para este identificador.",
        )

    feedback_id = repo.save_feedback(
        analysis_id=payload.analysis_id,
        rating=payload.rating,
        comment=payload.comment,
    )
    return FeedbackResponse(
        status="recorded",
        feedback_id=feedback_id,
        message="Obrigado! Seu feedback foi registrado para revisão humana.",
    )
