"""Testes unitários do analisador passivo de URLs."""

from app.heuristic.engine import HeuristicEngine
from app.heuristic.models import RiskLevel
from app.heuristic.url_analyzer import analyze_url, extract_urls


def test_legitimate_domain_has_low_risk():
    engine = HeuristicEngine()
    result = engine.analyze("https://www.nubank.com.br/ajuda", channel="url")
    assert result.risk_level == RiskLevel.LOW
    assert result.evidences == []
    assert any("não garante" in lim.lower() for lim in result.limitations)


def test_ip_literal_url_is_flagged():
    evidences, _ = analyze_url("http://192.168.10.55/login")
    codes = {e.code for e in evidences}
    assert "URL_IP_LITERAL" in codes
    assert "URL_NO_HTTPS" in codes
    assert "URL_SENSITIVE_PATH" in codes


def test_unicode_homograph_and_punycode_flagged():
    evidences_unicode, _ = analyze_url("https://nubanк.com.br/login")  # 'к' cirílico
    assert "URL_UNICODE_HOMOGRAPH" in {e.code for e in evidences_unicode}

    evidences_puny, _ = analyze_url("https://xn--nubnk-pta.com/entrar")
    assert "URL_UNICODE_HOMOGRAPH" in {e.code for e in evidences_puny}


def test_deceptive_brand_subdomain_flagged():
    evidences, _ = analyze_url("https://nubank.com.br.suporte-seguro.xyz/verificar")
    codes = {e.code for e in evidences}
    assert "URL_DECEPTIVE_BRAND" in codes
    assert "URL_SUSPICIOUS_TLD" in codes
    assert "URL_SENSITIVE_PATH" in codes


def test_typosquatting_flagged():
    evidences, _ = analyze_url("https://bradesc0.com.br/atualizar")
    codes = {e.code for e in evidences}
    assert "URL_TYPOSQUATTING" in codes


def test_at_sign_in_url_flagged():
    evidences, _ = analyze_url("https://banco.gov.br@site-malicioso.top/pix")
    codes = {e.code for e in evidences}
    assert "URL_AT_SIGN" in codes
    assert "URL_SUSPICIOUS_TLD" in codes


def test_extract_urls_strips_trailing_punctuation():
    urls = extract_urls("Acesse https://bit.ly/3xyz123, urgente!")
    assert urls == ["https://bit.ly/3xyz123"]
