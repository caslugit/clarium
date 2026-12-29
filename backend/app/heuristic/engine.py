"""Motor heurístico principal (independente de IA e 100% passivo)."""

from typing import List

from .models import Evidence, HeuristicResult, RiskLevel
from .rules_data import RULES_VERSION
from .text_analyzer import analyze_text
from .url_analyzer import analyze_url, extract_urls


def _score_to_risk_level(score: int) -> RiskLevel:
    """Converte a pontuação acumulada em faixa de risco compreensível."""
    if score >= 70:
        return RiskLevel.CRITICAL
    if score >= 45:
        return RiskLevel.HIGH
    if score >= 20:
        return RiskLevel.MODERATE
    return RiskLevel.LOW


def _build_recommendations(evidences: List[Evidence], has_urls: bool) -> List[str]:
    """Gera recomendações práticas em linguagem acessível."""
    recs: List[str] = []
    categories = {e.category for e in evidences}

    if has_urls or "estrutura_url" in categories or "dominio_enganoso" in categories:
        recs.append(
            "Não clique no link recebido. Acesse o site ou aplicativo oficial digitando "
            "o endereço diretamente no navegador ou usando o app já instalado."
        )
    if "coleta_dados" in categories:
        recs.append(
            "Nunca informe senhas, CPF, dados de cartão ou códigos recebidos por SMS "
            "através de links ou respostas a mensagens."
        )
    if "fraude_pagamento" in categories:
        recs.append(
            "Não faça transferências via PIX nem pague boletos ou taxas de liberação "
            "sem confirmar a cobrança por um canal oficial."
        )
    if "engenharia_social" in categories or "fraude_beneficio" in categories:
        recs.append(
            "Desconfie de pressa, ameaças de bloqueio ou prêmios inesperados. Em caso de "
            "dúvida, ligue para o número oficial impresso no verso do seu cartão ou site oficial."
        )

    if not recs:
        recs.append(
            "Mesmo sem sinais óbvios detectados, confirme a identidade do remetente por "
            "um canal oficial antes de clicar em links, baixar arquivos ou enviar dados."
        )

    return recs


def _build_limitations() -> List[str]:
    """Explicita as limitações da análise passiva (nunca garante segurança total)."""
    return [
        "Esta análise é passiva: o sistema não acessa o link nem verifica o conteúdo real da página.",
        "Os sinais encontrados são indícios de risco, não provas definitivas de fraude.",
        "A ausência de indícios detectados não garante que a mensagem ou o link seja seguro.",
    ]


class HeuristicEngine:
    """Executa análise heurística determinística sobre URLs e mensagens."""

    def analyze(self, content: str, channel: str = "message") -> HeuristicResult:
        """Analisa o conteúdo informado e retorna um HeuristicResult estruturado."""
        evidences: List[Evidence] = []
        extracted_urls: List[str] = []

        if channel == "url":
            extracted_urls = [content.strip()]
            url_evidences, _ = analyze_url(content)
            evidences.extend(url_evidences)
        else:
            extracted_urls = extract_urls(content)
            for url in extracted_urls[:5]:  # Limita quantidade de URLs processadas por mensagem
                url_evidences, _ = analyze_url(url)
                evidences.extend(url_evidences)
            evidences.extend(analyze_text(content))

        # Remove duplicatas mantendo a primeira ocorrência de cada código
        deduped: List[Evidence] = []
        seen_codes = set()
        for ev in evidences:
            if ev.code not in seen_codes:
                seen_codes.add(ev.code)
                deduped.append(ev)

        raw_score = sum(ev.weight for ev in deduped)
        score = min(100, raw_score)
        risk_level = _score_to_risk_level(score)

        return HeuristicResult(
            score=score,
            risk_level=risk_level,
            rules_version=RULES_VERSION,
            evidences=deduped,
            extracted_urls=extracted_urls,
            limitations=_build_limitations(),
            recommendations=_build_recommendations(deduped, bool(extracted_urls)),
        )
