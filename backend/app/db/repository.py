"""Repositório SQLite com queries 100% parametrizadas e sem armazenamento de PII."""

import json
from datetime import datetime, timezone
from typing import List, Optional

from app.db.database import get_connection, init_db


class AnalysisRepository:
    """Persiste metadados anonimizados de análises e feedback voluntário."""

    def __init__(self, db_path: str) -> None:
        self._db_path = db_path
        init_db(db_path)

    @staticmethod
    def _utc_now() -> str:
        return datetime.now(timezone.utc).isoformat()

    def ensure_rule_version(self, version: str, description: str) -> None:
        """Registra a versão das regras caso ainda não exista."""
        conn = get_connection(self._db_path)
        try:
            conn.execute(
                """
                INSERT OR IGNORE INTO rule_versions (version, description, created_at)
                VALUES (?, ?, ?)
                """,
                (version, description, self._utc_now()),
            )
            conn.commit()
        finally:
            conn.close()

    def save_anonymized_analysis(
        self,
        *,
        analysis_id: str,
        content_hash: str,
        channel: str,
        risk_level: str,
        score: int,
        rules_version: str,
        evidence_codes: List[str],
        ai_available: bool,
    ) -> None:
        """Salva apenas hash SHA-256 e metadados; nunca armazena o texto original."""
        conn = get_connection(self._db_path)
        try:
            conn.execute(
                """
                INSERT INTO anonymized_analyses (
                    analysis_id,
                    content_hash,
                    channel,
                    risk_level,
                    score,
                    rules_version,
                    evidence_codes,
                    ai_available,
                    created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    analysis_id,
                    content_hash,
                    channel,
                    risk_level,
                    score,
                    rules_version,
                    json.dumps(evidence_codes),
                    1 if ai_available else 0,
                    self._utc_now(),
                ),
            )
            conn.commit()
        finally:
            conn.close()

    def analysis_exists(self, analysis_id: str) -> bool:
        """Verifica se um analysis_id existe no banco."""
        conn = get_connection(self._db_path)
        try:
            row = conn.execute(
                "SELECT 1 FROM anonymized_analyses WHERE analysis_id = ? LIMIT 1",
                (analysis_id,),
            ).fetchone()
            return row is not None
        finally:
            conn.close()

    def save_feedback(
        self,
        *,
        analysis_id: str,
        rating: str,
        comment: Optional[str] = None,
    ) -> int:
        """Registra feedback voluntário para curadoria humana (curated=0)."""
        conn = get_connection(self._db_path)
        try:
            cursor = conn.execute(
                """
                INSERT INTO user_feedback (
                    analysis_id,
                    rating,
                    comment,
                    curated,
                    created_at
                ) VALUES (?, ?, ?, 0, ?)
                """,
                (analysis_id, rating, (comment or "").strip()[:300], self._utc_now()),
            )
            conn.commit()
            return int(cursor.lastrowid)
        finally:
            conn.close()
