"""Tests for utils."""

import pytest
from nightly.utils import (
    is_valid_eval_result,
    is_valid_eval_result_map,
    sanitize_attributes,
    sanitize_flag_keys,
    sanitize_string,
)


def test_sanitize_string_non_string():
    assert sanitize_string(None) == ""
    assert sanitize_string(123) == ""
    assert sanitize_string({}) == ""


def test_sanitize_string_valid():
    assert sanitize_string("  user123  ") == "user123"
    assert sanitize_string("abc") == "abc"


def test_sanitize_string_empty():
    assert sanitize_string("") == ""
    assert sanitize_string("   ") == ""


def test_sanitize_string_truncate():
    long_str = "a" * 300
    assert len(sanitize_string(long_str)) == 200


def test_sanitize_flag_keys():
    assert sanitize_flag_keys(["flag1", "flag2"]) == ["flag1", "flag2"]
    assert sanitize_flag_keys(["  flag1  ", "", "flag2"]) == ["flag1", "flag2"]
    assert sanitize_flag_keys(None) == []
    assert sanitize_flag_keys("string") == []


def test_is_valid_eval_result():
    assert is_valid_eval_result({"value": True, "variant": "on"}) is True
    assert is_valid_eval_result({"value": False, "variant": "off"}) is True
    assert is_valid_eval_result(None) is False
    assert is_valid_eval_result({"value": True}) is False


def test_is_valid_eval_result_map():
    assert is_valid_eval_result_map({"flag1": {"value": True, "variant": "on"}}) is True
    assert is_valid_eval_result_map({}) is True
    assert is_valid_eval_result_map(None) is False
    assert is_valid_eval_result_map({"flag1": {"value": True}}) is False


def test_sanitize_attributes():
    assert sanitize_attributes({"plan": "pro", "country": "BR"}) == {
        "plan": "pro",
        "country": "BR",
    }
    assert sanitize_attributes(None) == {}
    assert sanitize_attributes({"a": "ok", "b": 123}) == {"a": "ok"}
