"""Rate limiter em memória por IP usando janela deslizante."""

import time
from collections import deque
from threading import Lock
from typing import Deque, Dict, Tuple


class InMemoryRateLimiter:
    """Limita requisições por chave (ex.: IP) para mitigar abuso de recursos."""

    def __init__(self, max_requests: int, window_seconds: int) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: Dict[str, Deque[float]] = {}
        self._lock = Lock()

    def is_allowed(self, key: str) -> Tuple[bool, int]:
        """Retorna (permitido, retry_after_segundos)."""
        now = time.monotonic()
        cutoff = now - self.window_seconds

        with self._lock:
            bucket = self._hits.setdefault(key, deque())
            while bucket and bucket[0] <= cutoff:
                bucket.popleft()

            if len(bucket) >= self.max_requests:
                retry_after = max(1, int(self.window_seconds - (now - bucket[0])) + 1)
                return False, retry_after

            bucket.append(now)

            # Limpeza simples para evitar crescimento ilimitado do dicionário em memória
            if len(self._hits) > 5000:
                stale = [k for k, q in self._hits.items() if not q or q[-1] <= cutoff]
                for k in stale:
                    del self._hits[k]

            return True, 0
