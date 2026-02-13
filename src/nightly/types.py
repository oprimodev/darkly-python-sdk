"""Type definitions for Nightly SDK."""

from typing import TypedDict


class EvalResult(TypedDict):
    """Result of evaluating a single flag."""

    value: bool
    variant: str


EvalResultMap = dict[str, EvalResult]

NIGHTLY_API_URL = "https://api.nightly.dev"
