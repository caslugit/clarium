"""Analisador passivo de URLs.

Executa apenas inspeção sintática e estrutural (sem requisições HTTP ou DNS).
"""

import ipaddress
import re
import unicodedata
from typing import List, Tuple
from urllib.parse import urlparse

from .models import Evidence
from .rules_data import (
    BRAND_KEYWORDS,
    PROTECTED_DOMAINS,
    SUSPICIOUS_TLDS,
    URL_SHORTENERS,
)

# Regex conservadora para extrair URLs de mensagens sem capturar pontuação final.
URL_EXTRACT_RE = re.compile(
    r"(?i)\b(?:https?://|www\.)[^\s<>\"'\)\]]+",
)

SUSPICIOUS_PATH_KEYWORDS = (
    "login",
    "signin",
    "verificar",
    "atualizar",
    "seguranca",
    "desbloqueio",
    "premio",
    "resgate",
    "pix",
    "boleto",
)


def extract_urls(text: str) -> List[str]:
    """Extrai URLs de um texto, removendo pontuação final comum."""
    raw_matches = URL_EXTRACT_RE.findall(text)
    cleaned: List[str] = []
    for match in raw_matches:
        url = match.rstrip(".,;:!?")
        if url and url not in cleaned:
            cleaned.append(url)
    return cleaned


def _normalize_url(raw_url: str) -> str:
    """Garante esquema para que urlparse separe corretamente host e caminho."""
    stripped = raw_url.strip()
    if not re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", stripped):
        return f"http://{stripped}"
    return stripped


def _levenshtein(a: str, b: str) -> int:
    """Calcula distância de edição entre duas strings curtas."""
    if a == b:
        return 0
    if len(a) < len(b):
        a, b = b, a
    if not b:
        return len(a)
    prev = list(range(len(b) + 1))
    for i, ca in enumerate(a, start=1):
        curr = [i]
        for j, cb in enumerate(b, start=1):
            cost = 0 if ca == cb else 1
            curr.append(min(curr[j - 1] + 1, prev[j] + 1, prev[j - 1] + cost))
        prev = curr
    return prev[-1]


def _is_ip_host(host: str) -> bool:
    """Verifica se o host é um endereço IPv4/IPv6 literal ou notação numérica."""
    candidate = host.strip("[]")
    try:
        ipaddress.ip_address(candidate)
        return True
    except ValueError:
        pass
    # Detecta IPv4 em formato decimal único ou hexadecimal (ex.: 0x7f000001)
    if re.fullmatch(r"(?:0x[0-9a-fA-F]+|\d+)", candidate):
        return True
    return False


def _has_deceptive_unicode(host: str) -> bool:
    """Detecta Punycode (xn--) ou caracteres não-ASCII potencialmente homógrafos."""
    if "xn--" in host.lower():
        return True
    for ch in host:
        if ord(ch) > 127:
            return True
        # Caracteres de controle ou invisíveis
        if unicodedata.category(ch).startswith("C"):
            return True
    return False


def _is_official_domain(host: str) -> bool:
    """Retorna True se o host for exatamente um domínio protegido ou subdomínio direto dele."""
    return any(host == d or host.endswith(f".{d}") for d in PROTECTED_DOMAINS)


def analyze_url(raw_url: str) -> Tuple[List[Evidence], str]:
    """Analisa uma única URL de forma 100% passiva e retorna indícios encontrados."""
    evidences: List[Evidence] = []
    normalized = _normalize_url(raw_url)
    parsed = urlparse(normalized)
    host = (parsed.hostname or "").lower().rstrip(".")

    if not host:
        return evidences, raw_url

    # 1. Uso de '@' antes do host (engana o usuário sobre o destino real)
    if "@" in parsed.netloc:
        evidences.append(
            Evidence(
                code="URL_AT_SIGN",
                category="estrutura_url",
                title="Uso de '@' no endereço do link",
                description=(
                    "O caractere '@' pode ser usado para exibir um nome confiável antes "
                    "do símbolo, enquanto o navegador acessa outro domínio depois dele."
                ),
                weight=30,
                sample=host,
            )
        )

    # 2. Endereço IP literal no lugar de domínio
    if _is_ip_host(host):
        evidences.append(
            Evidence(
                code="URL_IP_LITERAL",
                category="estrutura_url",
                title="Link aponta diretamente para um endereço IP",
                description=(
                    "Sites legítimos de bancos, lojas e órgãos públicos usam nomes de "
                    "domínio oficiais, não endereços numéricos (IP)."
                ),
                weight=35,
                sample=host,
            )
        )

    # 3. Unicode enganoso / Punycode (ataque homógrafo)
    if _has_deceptive_unicode(host):
        evidences.append(
            Evidence(
                code="URL_UNICODE_HOMOGRAPH",
                category="dominio_enganoso",
                title="Caracteres especiais ou Punycode (xn--) no domínio",
                description=(
                    "O domínio contém caracteres de outros alfabetos ou codificação 'xn--', "
                    "técnica usada para imitar visualmente letras comuns."
                ),
                weight=35,
                sample=host,
            )
        )

    # 4. Encurtador de URL
    if any(host == s or host.endswith(f".{s}") for s in URL_SHORTENERS):
        evidences.append(
            Evidence(
                code="URL_SHORTENER",
                category="estrutura_url",
                title="Uso de encurtador de link",
                description=(
                    "Links encurtados escondem o site real de destino, dificultando saber "
                    "para onde você será levado antes de clicar."
                ),
                weight=15,
                sample=host,
            )
        )

    # 5. TLD suspeito
    if any(host.endswith(tld) for tld in SUSPICIOUS_TLDS):
        evidences.append(
            Evidence(
                code="URL_SUSPICIOUS_TLD",
                category="estrutura_url",
                title="Terminação de domínio pouco usual",
                description=(
                    "A extensão deste domínio é frequentemente utilizada em campanhas "
                    "temporárias de golpes por ter custo muito baixo ou gratuito."
                ),
                weight=15,
                sample=host,
            )
        )

    # 6. Subdomínios enganosos ou excessivos (ex.: nubank.com.br.suporte-x.xyz)
    labels = [lbl for lbl in host.split(".") if lbl]
    is_official = _is_official_domain(host)
    if not is_official and not _is_ip_host(host):
        brand_in_host = next((b for b in BRAND_KEYWORDS if b in host.replace("-", "")), None)
        if brand_in_host:
            evidences.append(
                Evidence(
                    code="URL_DECEPTIVE_BRAND",
                    category="dominio_enganoso",
                    title="Nome de marca conhecida dentro de domínio não oficial",
                    description=(
                        f"O endereço cita '{brand_in_host}', mas não pertence ao domínio oficial "
                        "da marca. Golpistas usam subdomínios ou combinações para parecerem legítimos."
                    ),
                    weight=32,
                    sample=host,
                )
            )
        elif len(labels) >= 4:
            evidences.append(
                Evidence(
                    code="URL_EXCESSIVE_SUBDOMAINS",
                    category="estrutura_url",
                    title="Excesso de subdomínios no endereço",
                    description=(
                        "O link possui muitas divisões antes do domínio principal, padrão "
                        "comum para esconder o verdadeiro site de destino."
                    ),
                    weight=18,
                    sample=host,
                )
            )

        # 7. Typosquatting (semelhança visual / distância de edição com domínios protegidos)
        if not brand_in_host:
            for protected in PROTECTED_DOMAINS:
                dist = _levenshtein(host, protected)
                if 1 <= dist <= 2:
                    evidences.append(
                        Evidence(
                            code="URL_TYPOSQUATTING",
                            category="dominio_enganoso",
                            title="Domínio muito parecido com um site oficial",
                            description=(
                                f"O endereço '{host}' difere por apenas {dist} caractere(s) "
                                f"do domínio legítimo '{protected}'."
                            ),
                            weight=32,
                            sample=host,
                        )
                    )
                    break

    # 8. HTTP sem criptografia (quando explicitamente http://)
    if raw_url.strip().lower().startswith("http://"):
        evidences.append(
            Evidence(
                code="URL_NO_HTTPS",
                category="estrutura_url",
                title="Conexão sem criptografia (HTTP)",
                description=(
                    "O link usa 'http://' em vez de 'https://'. Sites legítimos que lidam "
                    "com dados pessoais usam HTTPS."
                ),
                weight=10,
                sample=host,
            )
        )

    # 9. Palavras sensíveis no caminho em domínio não oficial
    path_lower = f"{parsed.path}?{parsed.query}".lower()
    if not is_official and any(kw in path_lower for kw in SUSPICIOUS_PATH_KEYWORDS):
        evidences.append(
            Evidence(
                code="URL_SENSITIVE_PATH",
                category="estrutura_url",
                title="Caminho do link sugere login, pagamento ou verificação",
                description=(
                    "O link contém termos como login, verificação, prêmio ou PIX em um "
                    "domínio que não corresponde às marcas oficiais monitoradas."
                ),
                weight=12,
                sample=host,
            )
        )

    return evidences, raw_url
