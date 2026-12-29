"""Testes da persistência SQLite anonimizada, feedback e proteção contra SQL Injection."""

import sqlite3
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.main import create_app


@pytest.fixture()
def local_db_path():
    """Cria um caminho de banco SQLite isolado dentro de .pytest_cache."""
    cache_dir = Path(__file__).resolve().parent.parent / ".pytest_cache"
    cache_dir.mkdir(exist_ok=True)
    db_file = cache_dir / f"test_{uuid.uuid4().hex}.db"
    yield str(db_file)
    for suffix in ("", "-wal", "-shm"):
        candidate = Path(f"{db_file}{suffix}")
        if candidate.exists():
            candidate.unlink()


def test_anonymized_analysis_does_not_store_raw_content(local_db_path):
    client = TestClient(create_app(db_path=local_db_path))

    secret_message = "Meu CPF é 123.456.789-00 e minha senha é Segredo99"
    response = client.post(
        "/api/v1/analyze",
        json={"channel": "whatsapp", "content": secret_message},
    )
    assert response.status_code == 200
    analysis_id = response.json()["analysis_id"]

    conn = sqlite3.connect(local_db_path)
    rows = conn.execute(
        "SELECT analysis_id, content_hash, channel, risk_level FROM anonymized_analyses"
    ).fetchall()
    conn.close()

    assert len(rows) == 1
    assert rows[0][0] == analysis_id
    assert len(rows[0][1]) == 64  # SHA-256 hex
    assert "123.456.789-00" not in str(rows)
    assert "Segredo99" not in str(rows)


def test_feedback_endpoint_records_with_curated_zero(local_db_path):
    client = TestClient(create_app(db_path=local_db_path))

    analyze_resp = client.post(
        "/api/v1/analyze",
        json={"channel": "sms", "content": "URGENTE: Sua conta será suspensa hoje."},
    )
    analysis_id = analyze_resp.json()["analysis_id"]

    fb_resp = client.post(
        "/api/v1/feedback",
        json={
            "analysis_id": analysis_id,
            "rating": "helpful",
            "comment": "Explicou bem o risco.",
        },
    )
    assert fb_resp.status_code == 201
    assert fb_resp.json()["status"] == "recorded"

    conn = sqlite3.connect(local_db_path)
    fb_row = conn.execute(
        "SELECT analysis_id, rating, comment, curated FROM user_feedback"
    ).fetchone()
    conn.close()

    assert fb_row == (analysis_id, "helpful", "Explicou bem o risco.", 0)


def test_feedback_unknown_analysis_id_returns_404(local_db_path):
    client = TestClient(create_app(db_path=local_db_path))

    resp = client.post(
        "/api/v1/feedback",
        json={
            "analysis_id": "00000000-0000-0000-0000-000000000000",
            "rating": "false_positive",
        },
    )
    assert resp.status_code == 404


def test_sql_injection_attempt_in_feedback_is_safely_parameterized(local_db_path):
    client = TestClient(create_app(db_path=local_db_path))

    analyze_resp = client.post(
        "/api/v1/analyze",
        json={"channel": "email", "content": "Olá, segue o boleto."},
    )
    analysis_id = analyze_resp.json()["analysis_id"]

    sqli_comment = "'; DROP TABLE anonymized_analyses; --"
    fb_resp = client.post(
        "/api/v1/feedback",
        json={
            "analysis_id": analysis_id,
            "rating": "helpful",
            "comment": sqli_comment,
        },
    )
    assert fb_resp.status_code == 201

    conn = sqlite3.connect(local_db_path)
    count = conn.execute("SELECT COUNT(*) FROM anonymized_analyses").fetchone()[0]
    conn.close()
    assert count == 1
