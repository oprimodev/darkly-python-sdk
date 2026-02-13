"""Utility functions for Nightly SDK."""

MAX_KEY_LENGTH = 200


def sanitize_string(input_val: object, max_len: int = MAX_KEY_LENGTH) -> str:
    """Validate and sanitize string input."""
    if not isinstance(input_val, str):
        return ""
    trimmed = str(input_val).strip()
    if not trimmed or len(trimmed) > max_len:
        return trimmed[:max_len] if len(trimmed) > max_len else ""
    return trimmed


def sanitize_flag_keys(keys: object) -> list[str]:
    """Validate flag keys array."""
    if not isinstance(keys, list):
        return []
    return [k for k in (sanitize_string(k) for k in keys) if k]


def is_valid_eval_result(obj: object) -> bool:
    """Validate EvalResult structure."""
    if obj is None or not isinstance(obj, dict):
        return False
    return (
        isinstance(obj.get("value"), bool)
        and isinstance(obj.get("variant"), str)
    )


def is_valid_eval_result_map(obj: object) -> bool:
    """Validate full API response."""
    if obj is None or not isinstance(obj, dict):
        return False
    return all(
        isinstance(k, str) and is_valid_eval_result(v)
        for k, v in obj.items()
    )


def sanitize_attributes(attrs: object) -> dict[str, str]:
    """Sanitize attributes to str values only."""
    if attrs is None or not isinstance(attrs, dict):
        return {}
    return {
        sanitize_string(k): str(v)[:MAX_KEY_LENGTH]
        for k, v in attrs.items()
        if sanitize_string(k) and isinstance(v, str)
    }
