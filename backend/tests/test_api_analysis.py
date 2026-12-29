"""Testes funcionais e de segurança dos endpoints FastAPI."""

from fastapi.testclient import TestClient

from app.main import create_app
from app.security.rate_limit import InMemoryRateLimiter


def test_health_endpoint_and_security_headers():
    client = TestClient(create_app())
    response = client.get("/api/v1/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "rules_version" in data

    # Verifica cabeçalhos de segurança obrigatórios
    assert "default-src 'self'" in response.headers["content-security-policy"]
    assert response.headers["x-content-type-options"] == "nosniff"
    assert response.headers["x-frame-options"] == "DENY"


def test_analyze_endpoint_returns_structured_report():
    client = TestClient(create_app())
    response = client.post(
        "/api/v1/analyze",
        json={
            "channel": "whatsapp",
            "content": (
                "URGENTE: Informe seu CPF e senha em https://nubank.com.br.ajuda.xyz/login"
            ),
        },
    )

    assert response.status_code == 200
    data = response.json()
    assert data["risk_level"] in {"alto", "critico"}
    assert data["score"] >= 45
    assert len(data["evidences"]) >= 2
    assert len(data["limitations"]) >= 2
    assert len(data["recommendations"]) >= 1
    assert data["ai_analysis"]["available"] is False


def test_analyze_rejects_blank_content():
    client = TestClient(create_app())
    response = client.post(
        "/api/v1/analyze",
        json={"channel": "sms", "content": "    "},
    )
    assert response.status_code == 422


def test_analyze_rejects_oversized_payload():
    client = TestClient(create_app())
    huge_text = "A" * 11000
    response = client.post(
        "/api/v1/analyze",
        json={"channel": "email", "content": huge_text},
    )
    assert response.status_code == 413


def test_rate_limiter_blocks_excessive_requests():
    limiter = InMemoryRateLimiter(max_requests=2, window_seconds=60)
    assert limiter.is_allowed("127.0.0.1")[0] is True
    assert limiter.is_allowed("127.0.0.1")[0] is True
    allowed, retry_after = limiter.is_allowed("127.0.0.1")
    assert allowed is False
    assert retry_after >= 1
