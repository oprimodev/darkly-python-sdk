"""Tests for circuit breaker."""

import pytest
from nightly.circuit_breaker import CircuitBreaker


def test_opens_after_n_failures():
    cb = CircuitBreaker(failure_threshold=2)
    assert cb.can_attempt() is True
    cb.record_failure()
    assert cb.can_attempt() is True
    cb.record_failure()
    assert cb.can_attempt() is False
    assert cb.get_state() == "open"


def test_transitions_to_half_open_after_cooldown():
    cb = CircuitBreaker(failure_threshold=1, cooldown_seconds=0)
    cb.record_failure()
    assert cb.can_attempt() is False
    import time
    time.sleep(0.01)
    assert cb.can_attempt() is True
    assert cb.get_state() == "half_open"


def test_closes_after_success_in_half_open():
    cb = CircuitBreaker(failure_threshold=1, cooldown_seconds=0)
    cb.record_failure()
    import time
    time.sleep(0.01)
    cb.can_attempt()
    cb.record_success()
    assert cb.get_state() == "closed"
    assert cb.can_attempt() is True


def test_reopens_on_failure_in_half_open():
    cb = CircuitBreaker(failure_threshold=1, cooldown_seconds=0)
    cb.record_failure()
    import time
    time.sleep(0.01)
    cb.can_attempt()
    cb.record_failure()
    assert cb.get_state() == "open"
    assert cb.can_attempt() is False


def test_can_be_disabled():
    cb = CircuitBreaker(enabled=False, failure_threshold=1)
    cb.record_failure()
    cb.record_failure()
    assert cb.can_attempt() is True
