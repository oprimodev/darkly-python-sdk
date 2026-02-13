"""Circuit breaker for API resilience."""

from __future__ import annotations

import time
from typing import Literal

CircuitState = Literal["closed", "open", "half_open"]


class CircuitBreaker:
    """Circuit breaker to fail fast when API is unavailable."""

    def __init__(
        self,
        failure_threshold: int = 5,
        cooldown_seconds: int = 30,
        enabled: bool = True,
    ) -> None:
        self._threshold = failure_threshold
        self._cooldown_ms = cooldown_seconds * 1000
        self._enabled = enabled
        self._state: CircuitState = "closed"
        self._failure_count = 0
        self._cooldown_ends_at = 0.0

    def can_attempt(self) -> bool:
        """Return True if a request can be attempted."""
        if not self._enabled:
            return True
        if self._state == "closed":
            return True
        if self._state == "half_open":
            return True
        if self._state == "open":
            if time.time() * 1000 >= self._cooldown_ends_at:
                self._state = "half_open"
                return True
            return False
        return False

    def record_success(self) -> None:
        """Call after successful request."""
        if not self._enabled:
            return
        self._failure_count = 0
        self._state = "closed"

    def record_failure(self) -> None:
        """Call after failed request."""
        if not self._enabled:
            return
        if self._state == "half_open":
            self._state = "open"
            self._cooldown_ends_at = time.time() * 1000 + self._cooldown_ms
            return
        self._failure_count += 1
        if self._failure_count >= self._threshold:
            self._state = "open"
            self._cooldown_ends_at = time.time() * 1000 + self._cooldown_ms

    def get_state(self) -> CircuitState:
        """Return current state."""
        return self._state
