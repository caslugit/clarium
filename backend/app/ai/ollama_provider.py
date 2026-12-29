"""Provedor Ollama local com proteção contra SSRF, abuso de recursos e Prompt Injection."""

import asyncio
import json
from typing import List, Optional, Sequence
from urllib.parse import urlparse

import httpx
from pydantic import BaseModel, Field, ValidationError

from app.ai.base import LLMProvider
from app.ai.prompts import SYSTEM_PROMPT, build_user_prompt
from app.heuristic.models import Evidence
from app.schemas.analysis import AIAnalysisOut, ChannelType


class _OllamaStructuredOutput(BaseModel):
    """Validação estrita do JSON retornado pelo modelo."""

    summary: str = Field(..., min_length=1, max_length=1000)
    manipulation_tactics: List[str] = Field(default_factory=list, max_length=6)
    guidance: List[str] = Field(default_factory=list, max_length=6)


def _validate_ollama_url(base_url: str) -> str:
    """Garante esquema HTTP/HTTPS válido e evita URLs malformadas."""
    cleaned = base_url.strip().rstrip("/")
    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("URL do Ollama inválida. Use http://127.0.0.1:11434 ou similar.")
    return cleaned


class OllamaProvider(LLMProvider):
    """Cliente assíncrono para Ollama com semáforo de concorrência e degradação graciosa."""

    def __init__(
        self,
        base_url: str,
        model: str,
        timeout_seconds: float = 15.0,
        max_concurrency: int = 2,
        transport: Optional[httpx.AsyncBaseTransport] = None,
    ) -> None:
        self._base_url = _validate_ollama_url(base_url)
        self._model = model
        self._timeout_seconds = timeout_seconds
        self._semaphore = asyncio.Semaphore(max(1, max_concurrency))
        self._transport = transport

    def _build_client(self, timeout: float) -> httpx.AsyncClient:
        # follow_redirects=False ajuda a prevenir desvios inesperados (SSRF)
        return httpx.AsyncClient(
            base_url=self._base_url,
            timeout=httpx.Timeout(timeout),
            follow_redirects=False,
            trust_env=False,
            transport=self._transport,
        )

    async def is_available(self) -> bool:
        """Consulta rápida (/api/tags) para saber se o serviço Ollama está respondendo."""
        try:
            async with self._build_client(timeout=1.5) as client:
                response = await client.get("/api/tags")
                response.raise_for_status()
                models = response.json().get("models", [])
                return any(
                    item.get("name") in {self._model, self._model + ":latest"}
                    for item in models if isinstance(item, dict)
                )
        except (httpx.HTTPError, ValueError, AttributeError, TypeError):
            return False

    async def analyze_context(
        self,
        content: str,
        channel: ChannelType,
        risk_level: str,
        evidences: Sequence[Evidence],
    ) -> AIAnalysisOut:
        """Envia o contexto ao Ollama respeitando concorrência, timeout e schema JSON."""
        user_prompt = build_user_prompt(
            content=content,
            channel=channel,
            risk_level=risk_level,
            evidences=evidences,
        )
        payload = {
            "model": self._model,
            "stream": False,
            "format": "json",
            "options": {"temperature": 0.2},
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        }

        try:
            async with self._semaphore:
                async with self._build_client(timeout=self._timeout_seconds) as client:
                    response = await client.post("/api/chat", json=payload)
                    response.raise_for_status()
        except httpx.TimeoutException:
            return AIAnalysisOut(
                available=False,
                provider="ollama",
                model=self._model,
                unavailable_reason="A IA local demorou para responder (timeout). Exibindo análise heurística.",
            )
        except httpx.HTTPError:
            return AIAnalysisOut(
                available=False,
                provider="ollama",
                model=self._model,
                unavailable_reason="Serviço Ollama indisponível no momento. Exibindo análise heurística.",
            )

        try:
            data = response.json()
            raw_text = data.get("message", {}).get("content", "")
            parsed_json = json.loads(raw_text)
            validated = _OllamaStructuredOutput.model_validate(parsed_json)
        except (ValueError, ValidationError, TypeError):
            return AIAnalysisOut(
                available=False,
                provider="ollama",
                model=self._model,
                unavailable_reason="Resposta da IA local fora do formato esperado. Exibindo análise heurística.",
            )

        return AIAnalysisOut(
            available=True,
            provider="ollama",
            model=self._model,
            summary=validated.summary.strip(),
            manipulation_tactics=[t.strip()[:250] for t in validated.manipulation_tactics if t.strip()],
            guidance=[g.strip()[:300] for g in validated.guidance if g.strip()],
        )
