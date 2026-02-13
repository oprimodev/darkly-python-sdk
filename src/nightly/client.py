"""Nightly Feature Flag client."""

from __future__ import annotations

import hashlib
from typing import TYPE_CHECKING

from .cache import Cache
from .circuit_breaker import CircuitBreaker
from .fetcher import fetch_evaluate
from .types import NIGHTLY_API_URL
from .utils import sanitize_attributes, sanitize_flag_keys, sanitize_string

if TYPE_CHECKING:
    from .types import EvalResultMap


def _filter_results(all_results: EvalResultMap, keys: list[str]) -> EvalResultMap:
    if not keys:
        return all_results
    return {
        k: all_results.get(k, {"value": False, "variant": "off"})
        for k in keys
    }


def _hash_key(key: str) -> str:
    return hashlib.sha256(key.encode()).hexdigest()[:16]


class NightlyClient:
    """Nightly Feature Flag SDK client."""

    def __init__(
        self,
        sdk_key: str,
        *,
        base_url: str = NIGHTLY_API_URL,
        cache_ttl: int = 60,
        fallbacks: EvalResultMap | None = None,
        bootstrap: EvalResultMap | None = None,
        timeout: int = 10,
        circuit_breaker: dict | None = None,
    ) -> None:
        self._sdk_key = sdk_key
        self._base_url = base_url
        self._cache_ttl = cache_ttl
        self._fallbacks = fallbacks or {}
        self._bootstrap = bootstrap
        self._timeout = timeout
        self._user_id = ""
        self._attributes: dict[str, str] = {}
        self._cache: Cache | None = None
        self._hash: str | None = None
        cb_config = circuit_breaker or {}
        self._circuit_breaker = CircuitBreaker(
            failure_threshold=cb_config.get("failure_threshold", 5),
            cooldown_seconds=cb_config.get("cooldown_seconds", 30),
            enabled=cb_config.get("enabled", True),
        )

    def _get_cache(self) -> Cache:
        if self._cache is None:
            self._hash = _hash_key(self._sdk_key)
            self._cache = Cache(self._cache_ttl, self._hash)
        return self._cache

    def identify(self, user_id: str, attributes: dict[str, str] | None = None) -> None:
        """Set user for targeting."""
        self._user_id = sanitize_string(user_id)
        self._attributes = sanitize_attributes(attributes) if attributes else {}

    def _resolve_fallbacks(self, keys: list[str]) -> EvalResultMap:
        if not keys:
            return dict(self._fallbacks)
        return {
            k: self._fallbacks.get(k, {"value": False, "variant": "off"})
            for k in keys
        }

    def evaluate(self, flag_keys: list[str] | None = None) -> EvalResultMap:
        """Evaluate flags for current user."""
        keys = sanitize_flag_keys(flag_keys) if flag_keys else []
        uid = sanitize_string(self._user_id) or "anonymous"

        if not uid:
            return self._resolve_fallbacks(keys)

        cache = self._get_cache()

        if self._bootstrap:
            return _filter_results(self._bootstrap, keys) if keys else self._bootstrap

        from_cache = cache.get(uid)
        if from_cache:
            return _filter_results(from_cache, keys)

        if not self._circuit_breaker.can_attempt():
            stale = cache.get_stale(uid)
            if stale:
                return _filter_results(stale, keys)
            return self._resolve_fallbacks(keys)

        try:
            result = fetch_evaluate(
                self._base_url,
                self._sdk_key,
                uid,
                keys,
                self._attributes,
                self._timeout,
            )
            self._circuit_breaker.record_success()
            cache.set(uid, result)
            return _filter_results(result, keys)
        except Exception:
            self._circuit_breaker.record_failure()
            stale = cache.get_stale(uid)
            if stale:
                return _filter_results(stale, keys)
            return self._resolve_fallbacks(keys)

    def get_flag(self, flag_key: str) -> bool:
        """Get single flag value."""
        key = sanitize_string(flag_key)
        if not key:
            return False
        result = self.evaluate([key])
        return result.get(key, {}).get("value", False)
