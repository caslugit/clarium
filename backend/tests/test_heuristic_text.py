"""Testes unitários do analisador passivo de texto e motor heurístico."""

from app.heuristic.engine import HeuristicEngine
from app.heuristic.models import RiskLevel


def test_phishing_message_with_urgency_data_and_url_is_high_or_critical():
    engine = HeuristicEngine()
    msg = (
        "ÚLTIMO AVISO: Sua conta será suspensa hoje. "
        "Informe seu CPF e código SMS em https://itau-seguro.xyz/verificar"
    )
    result = engine.analyze(msg, channel="sms")
    codes = {e.code for e in result.evidences}

    assert "TXT_URGENCY_THREAT" in codes
    assert "TXT_PERSONAL_DATA" in codes
    assert "URL_DECEPTIVE_BRAND" in codes
    assert result.risk_level in {RiskLevel.HIGH, RiskLevel.CRITICAL}
    assert result.score >= 45


def test_false_promise_and_payment_request_flagged():
    engine = HeuristicEngine()
    msg = (
        "Parabéns! Você ganhou um PIX premiado de R$ 2.500. "
        "Pague a taxa de liberação para resgatar agora."
    )
    result = engine.analyze(msg, channel="whatsapp")
    codes = {e.code for e in result.evidences}

    assert "TXT_FALSE_PROMISE" in codes
    assert "TXT_PAYMENT_REQUEST" in codes
    assert result.risk_level in {RiskLevel.HIGH, RiskLevel.MODERATE, RiskLevel.CRITICAL}


def test_benign_message_returns_low_risk_with_limitations():
    engine = HeuristicEngine()
    result = engine.analyze("Oi, tudo bem? Vamos almoçar às 12h30?", channel="whatsapp")

    assert result.risk_level == RiskLevel.LOW
    assert result.score == 0
    assert result.evidences == []
    assert len(result.limitations) >= 2
    assert len(result.recommendations) >= 1
