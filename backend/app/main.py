"""Ponto de entrada FastAPI com middlewares de segurança (Security by Design)."""

from typing import Optional
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles

from app.api.routes_analysis import router as analysis_router
from app.api.routes_feedback import router as feedback_router
from app.api.routes_health import router as health_router
from app.config import settings
from app.db.repository import AnalysisRepository
from app.security.rate_limit import InMemoryRateLimiter
from app.services.risk_service import RiskService


def create_app(db_path: Optional[str] = None) -> FastAPI:
    """Cria e configura a aplicação FastAPI."""
    app = FastAPI(title=settings.app_name, version="0.1.0")
    repository = AnalysisRepository(db_path or settings.db_path)
    app.state.repository = repository
    app.state.risk_service = RiskService(repository=repository)

    rate_limiter = InMemoryRateLimiter(
        max_requests=settings.rate_limit_requests,
        window_seconds=settings.rate_limit_window_seconds,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=list(settings.cors_origins),
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type"],
    )

    @app.middleware("http")
    async def security_and_limits_middleware(request: Request, call_next):
        # 1. Proteção contra abuso de tamanho de requisição
        content_length = request.headers.get("content-length")
        if content_length is not None:
            try:
                if int(content_length) > settings.max_payload_bytes:
                    return JSONResponse(
                        status_code=413,
                        content={"detail": "Requisição excede o tamanho máximo permitido."},
                    )
            except ValueError:
                return JSONResponse(
                    status_code=400,
                    content={"detail": "Cabeçalho Content-Length inválido."},
                )

        if request.method in {"POST", "PUT", "PATCH"}:
            body = await request.body()
            if len(body) > settings.max_payload_bytes:
                return JSONResponse(
                    status_code=413,
                    content={"detail": "Requisição excede o tamanho máximo permitido."},
                )

        # 2. Rate limiting por IP
        client_ip = request.client.host if request.client else "unknown"
        allowed, retry_after = rate_limiter.is_allowed(client_ip)
        if not allowed:
            return JSONResponse(
                status_code=429,
                headers={"Retry-After": str(retry_after)},
                content={"detail": "Muitas requisições. Aguarde alguns segundos."},
            )

        response = await call_next(request)

        # 3. Cabeçalhos de segurança (CSP, anti-sniffing, anti-clickjacking)
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "object-src 'none'; frame-ancestors 'none'; base-uri 'self'"
        )
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["Referrer-Policy"] = "no-referrer"
        return response

    @app.exception_handler(Exception)
    async def unhandled_exception_handler(request: Request, exc: Exception):
        # Nunca vazar stack trace ou caminhos internos ao cliente
        return JSONResponse(
            status_code=500,
            content={"detail": "Erro interno ao processar a solicitação."},
        )

    app.include_router(health_router, prefix=settings.api_prefix)
    app.include_router(analysis_router, prefix=settings.api_prefix)
    app.include_router(feedback_router, prefix=settings.api_prefix)
    # O build estático é opcional durante o desenvolvimento com Vite.
    frontend_dist = Path(__file__).resolve().parents[2] / "frontend" / "dist"
    if frontend_dist.is_dir():
        app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")
    return app


app = create_app()
