"""In-memory cache for flag evaluations."""

from __future__ import annotations

import time
from typing import TYPE_CHECKING

from .utils import is_valid_eval_result_map

if TYPE_CHECKING:
    from .types import EvalResultMap


class Cache:
    """Simple TTL cache for evaluation results."""

    def __init__(self, ttl_seconds: int, sdk_key_hash: str) -> None:
        self._ttl = ttl_seconds
        self._hash = sdk_key_hash
        self._memory: dict[str, tuple[EvalResultMap, float]] = {}

    def _key(self, user_id: str) -> str:
        return f"{self._hash}:{user_id}"

    def get(self, user_id: str) -> EvalResultMap | None:
        """Get cached data if not expired."""
        entry = self._memory.get(self._key(user_id))
        if entry and time.time() < entry[1]:
            return entry[0]
        return None

    def get_stale(self, user_id: str) -> EvalResultMap | None:
        """Get cached data even if expired."""
        entry = self._memory.get(self._key(user_id))
        return entry[0] if entry else None

    def set(self, user_id: str, data: EvalResultMap) -> None:
        """Store data with TTL."""
        if not is_valid_eval_result_map(data):
            return
        key = self._key(user_id)
        expires_at = time.time() + self._ttl
        self._memory[key] = (data, expires_at)
