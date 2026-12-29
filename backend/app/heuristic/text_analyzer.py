"""Analisador passivo de texto para padrões de engenharia social e fraude."""

import re
from typing import List

from .models import Evidence
from .rules_data import TEXT_RULES

_COMPILED_RULES = tuple(
    (rule, re.compile(rule.pattern)) for rule in TEXT_RULES
)


def analyze_text(text: str) -> List[Evidence]:
    """Avalia o texto em busca de padrões conhecidos de engenharia social."""
    evidences: List[Evidence] = []
    if not text or not text.strip():
        return evidences

    for rule, compiled in _COMPILED_RULES:
        match = compiled.search(text)
        if match:
            evidences.append(
                Evidence(
                    code=rule.code,
                    category=rule.category,
                    title=rule.title,
                    description=rule.description,
                    weight=rule.weight,
                    sample=match.group(0)[:60],
                )
            )
    return evidences
