"""Tests for NightlyClient."""

import pytest
import responses
from nightly import NightlyClient
from nightly.types import EvalResultMap

VALID_RESPONSE: EvalResultMap = {
    "flag1": {"value": True, "variant": "on"},
    "flag2": {"value": False, "variant": "off"},
}


@responses.activate
def test_identify_evaluate_success():
    responses.get(
        "https://api.nightly.dev/api/v1/evaluate",
        json=VALID_RESPONSE,
    )
    client = NightlyClient(sdk_key="test-key")
    client.identify("user123", {"plan": "pro"})
    result = client.evaluate(["flag1", "flag2"])
    assert result == VALID_RESPONSE
    assert len(responses.calls) == 1
    assert "userId=user123" in responses.calls[0].request.url
    assert "flagKeys=flag1%2Cflag2" in responses.calls[0].request.url


@responses.activate
def test_evaluate_returns_fallbacks_when_api_fails():
    responses.get("https://api.nightly.dev/api/v1/evaluate", status=500)
    client = NightlyClient(
        sdk_key="test-key",
        fallbacks={"flag1": {"value": False, "variant": "off"}},
    )
    client.identify("user123")
    result = client.evaluate(["flag1", "flag2"])
    assert result["flag1"] == {"value": False, "variant": "off"}
    assert result["flag2"] == {"value": False, "variant": "off"}


@responses.activate
def test_evaluate_returns_fallbacks_when_circuit_open():
    responses.get("https://api.nightly.dev/api/v1/evaluate", status=500)
    client = NightlyClient(
        sdk_key="test-key",
        fallbacks={"flag1": {"value": False, "variant": "off"}},
        circuit_breaker={"failure_threshold": 2, "cooldown_seconds": 60},
    )
    client.identify("user123")
    client.evaluate(["flag1"])
    client.evaluate(["flag1"])
    result = client.evaluate(["flag1"])
    assert result == {"flag1": {"value": False, "variant": "off"}}
    assert len(responses.calls) == 2


@responses.activate
def test_circuit_breaker_can_be_disabled():
    responses.get("https://api.nightly.dev/api/v1/evaluate", status=500)
    client = NightlyClient(
        sdk_key="test-key",
        fallbacks={"flag1": {"value": False, "variant": "off"}},
        circuit_breaker={"enabled": False},
    )
    client.identify("user123")
    result = client.evaluate(["flag1"])
    assert result["flag1"] == {"value": False, "variant": "off"}
    assert len(responses.calls) >= 1


@responses.activate
def test_returns_bootstrap_when_provided():
    client = NightlyClient(
        sdk_key="test-key",
        bootstrap={"feature": {"value": True, "variant": "on"}},
    )
    client.identify("user123")
    result = client.evaluate(["feature"])
    assert result == {"feature": {"value": True, "variant": "on"}}
    assert len(responses.calls) == 0


@responses.activate
def test_get_flag():
    responses.get(
        "https://api.nightly.dev/api/v1/evaluate",
        json={"myflag": {"value": True, "variant": "on"}},
    )
    client = NightlyClient(sdk_key="test-key")
    client.identify("user123")
    assert client.get_flag("myflag") is True


def test_get_flag_empty_returns_false():
    client = NightlyClient(sdk_key="test-key")
    assert client.get_flag("") is False


@responses.activate
def test_uses_cache_on_second_evaluate():
    responses.get(
        "https://api.nightly.dev/api/v1/evaluate",
        json=VALID_RESPONSE,
    )
    client = NightlyClient(sdk_key="test-key")
    client.identify("user123")
    r1 = client.evaluate(["flag1"])
    r2 = client.evaluate(["flag1"])
    assert r1 == r2
    assert len(responses.calls) == 1
