"""Utilitários de privacidade (Privacy by Design)."""

import hashlib


def hash_content_sha256(content: str) -> str:
    """Gera hash SHA-256 determinístico sem armazenar o texto original."""
    normalized = content.strip().encode("utf-8")
    return hashlib.sha256(normalized).hexdigest()
