"""Configurações centrais da aplicação via variáveis de ambiente com padrões seguros."""

import os
from dataclasses import dataclass
from pathlib import Path
from typing import Tuple


def load_local_env() -> None:
    """Lê backend/.env sem sobrescrever variáveis já definidas no processo."""
    path = Path(__file__).resolve().parents[1] / '.env'
    if not path.is_file():
        return
    for line in path.read_text(encoding='utf-8-sig').splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        key, value = line.split('=', 1)
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


load_local_env()


@dataclass(frozen=True)
class Settings:
    """Configurações imutáveis do backend."""

    app_name: str = "Clarium — Prevenção de Crimes Digitais"
    api_prefix: str = "/api/v1"
    max_payload_bytes: int = int(os.getenv("FORBES_MAX_PAYLOAD_BYTES", "10240"))
    max_content_chars: int = int(os.getenv("FORBES_MAX_CONTENT_CHARS", "5000"))
    rate_limit_requests: int = int(os.getenv("FORBES_RATE_LIMIT_REQUESTS", "30"))
    rate_limit_window_seconds: int = int(os.getenv("FORBES_RATE_LIMIT_WINDOW_SECONDS", "60"))
    cors_origins: Tuple[str, ...] = tuple(
        origin.strip()
        for origin in os.getenv(
            "FORBES_CORS_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    )
    ollama_base_url: str = os.getenv("FORBES_OLLAMA_URL", "http://127.0.0.1:11434")
    ollama_model: str = os.getenv("FORBES_OLLAMA_MODEL", "qwen2.5:3b")
    ollama_timeout_seconds: float = float(os.getenv("FORBES_OLLAMA_TIMEOUT", "15.0"))
    ai_max_concurrency: int = int(os.getenv("FORBES_AI_MAX_CONCURRENCY", "2"))
    db_path: str = os.getenv("FORBES_DB_PATH", "forbes.db")


settings = Settings()
