"""Base de regras versionada para análise heurística passiva.

Todos os padrões aqui definidos geram apenas INDÍCIOS de risco, nunca provas definitivas.
"""

from dataclasses import dataclass
from typing import Tuple

RULES_VERSION = "1.0.0"

# Domínios legítimos frequentemente imitados em golpes (Brasil e global).
PROTECTED_DOMAINS: Tuple[str, ...] = (
    "gov.br",
    "caixa.gov.br",
    "bb.com.br",
    "itau.com.br",
    "bradesco.com.br",
    "santander.com.br",
    "nubank.com.br",
    "inter.co",
    "c6bank.com.br",
    "mercadolivre.com.br",
    "mercadopago.com.br",
    "correios.com.br",
    "receita.fazenda.gov.br",
    "whatsapp.com",
    "google.com",
    "microsoft.com",
    "apple.com",
    "amazon.com.br",
    "netflix.com",
    "paypal.com",
)

# Nomes de marcas para detectar uso enganoso em subdomínios ou domínios compostos.
BRAND_KEYWORDS: Tuple[str, ...] = (
    "nubank",
    "bradesco",
    "itau",
    "santander",
    "caixa",
    "bancodobrasil",
    "mercadolivre",
    "mercadopago",
    "correios",
    "receitafederal",
    "serasa",
    "whatsapp",
    "govbr",
    "apple",
    "microsoft",
    "google",
    "netflix",
    "amazon",
    "paypal",
)

# TLDs frequentemente abusados por campanhas de phishing de baixo custo.
SUSPICIOUS_TLDS: Tuple[str, ...] = (
    ".xyz",
    ".top",
    ".click",
    ".loan",
    ".win",
    ".gq",
    ".tk",
    ".ml",
    ".cf",
    ".ga",
    ".buzz",
    ".work",
    ".icu",
    ".vip",
    ".cyou",
    ".cfd",
)

URL_SHORTENERS: Tuple[str, ...] = (
    "bit.ly",
    "tinyurl.com",
    "t.co",
    "cutt.ly",
    "is.gd",
    "rebrand.ly",
    "shorturl.at",
    "encurtador.com.br",
    "ow.ly",
    "rb.gy",
)


@dataclass(frozen=True)
class TextRule:
    """Regra textual baseada em expressão regular."""

    code: str
    category: str
    title: str
    description: str
    weight: int
    pattern: str


TEXT_RULES: Tuple[TextRule, ...] = (
    TextRule(
        code="TXT_URGENCY_THREAT",
        category="engenharia_social",
        title="Linguagem de urgência ou ameaça",
        description=(
            "A mensagem pressiona por uma ação imediata ou ameaça bloqueio, multa "
            "ou cancelamento — tática comum para impedir que você verifique a informação."
        ),
        weight=20,
        pattern=(
            r"(?i)\b("
            r"último aviso|ultimo aviso|bloqueio imediato|conta será suspensa|"
            r"conta sera suspensa|será bloqueada|sera bloqueada|prazo expira|"
            r"aja agora|urgente|em até 24h|em ate 24h|mandado|protesto|"
            r"cancelamento automático|cancelamento automatico|evite multa"
            r")\b"
        ),
    ),
    TextRule(
        code="TXT_FALSE_PROMISE",
        category="fraude_beneficio",
        title="Promessa de benefício, prêmio ou dinheiro fácil",
        description=(
            "Promessas de prêmios, saques inesperados ou bônus exclusivos costumam "
            "ser usadas como isca para roubo de dados ou cobranças falsas."
        ),
        weight=22,
        pattern=(
            r"(?i)\b("
            r"você ganhou|voce ganhou|prêmio|premio|resgate seu|"
            r"dinheiro esquecido|valores a receber|pix premiado|"
            r"cashback liberado|bônus exclusivo|bonus exclusivo|sorteio|contemplado"
            r")\b"
        ),
    ),
    TextRule(
        code="TXT_PERSONAL_DATA",
        category="coleta_dados",
        title="Solicitação de dados pessoais ou credenciais",
        description=(
            "Pede informações sensíveis (como senha, CPF, código SMS ou cartão). "
            "Instituições legítimas não solicitam senhas ou códigos por mensagem."
        ),
        weight=28,
        pattern=(
            r"(?i)\b("
            r"informe seu cpf|digite seu cpf|confirme seu cpf|"
            r"sua senha|código sms|codigo sms|código de verificação|codigo de verificacao|"
            r"token de segurança|token de seguranca|cvv|número do cartão|numero do cartao|"
            r"atualize seu cadastro|confirme seus dados|chave de segurança|chave de seguranca"
            r")\b"
        ),
    ),
    TextRule(
        code="TXT_PAYMENT_REQUEST",
        category="fraude_pagamento",
        title="Solicitação suspeita de pagamento ou taxa",
        description=(
            "Solicita pagamento antecipado (PIX, boleto ou taxa de liberação/alfândega), "
            "padrão recorrente em golpes de falsa entrega e falso empréstimo."
        ),
        weight=25,
        pattern=(
            r"(?i)\b("
            r"taxa de liberação|taxa de liberacao|taxa alfandegária|taxa alfandegaria|"
            r"pague a taxa|desbloqueio mediante|transferência via pix|transferencia via pix|"
            r"faça um pix|faca um pix|boleto em aberto|regularize o pagamento"
            r")\b"
        ),
    ),
    TextRule(
        code="TXT_IMPERSONATION",
        category="engenharia_social",
        title="Possível tentativa de se passar por suporte ou conhecido",
        description=(
            "Usa abordagem típica de falsa central de atendimento ou golpe do 'novo número' "
            "para ganhar confiança rapidamente."
        ),
        weight=18,
        pattern=(
            r"(?i)\b("
            r"central de atendimento|sou do suporte|gerente do banco|"
            r"não compartilhe com ninguém|nao compartilhe com ninguem|"
            r"troquei de número|troquei de numero|número novo|numero novo|"
            r"oi mãe|oi mae|oi pai"
            r")\b"
        ),
    ),
)
