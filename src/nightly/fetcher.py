"""HTTP fetcher for evaluate API."""

from __future__ import annotations

import json
import time
from typing import TYPE_CHECKING

import requests

from .utils import is_valid_eval_result_map

if TYPE_CHECKING:
    from .types import EvalResultMap

DEFAULT_TIMEOUT = 10
MAX_RETRIES = 3
RETRY_DELAYS = [1, 2, 4]


def _resolve_base_url(base_url: str) -> str:
    u = base_url.rstrip("/")
    return f"{u}/api/v1/evaluate" if u else "/api/v1/evaluate"


def fetch_evaluate(
    base_url: str,
    sdk_key: str,
    user_id: str,
    flag_keys: list[str],
    attributes: dict[str, str] | None = None,
    timeout: int = DEFAULT_TIMEOUT,
) -> EvalResultMap:
    """Fetch flag evaluations from API."""
    url = _resolve_base_url(base_url)
    params: dict[str, str] = {"userId": user_id}
    if flag_keys:
        params["flagKeys"] = ",".join(flag_keys)
    if attributes:
        params["attributes"] = json.dumps(attributes)

    last_error: Exception | None = None
    for attempt in range(MAX_RETRIES):
        try:
            resp = requests.get(
                url,
                params=params,
                headers={"X-SDK-Key": sdk_key},
                timeout=timeout,
            )
            if resp.ok:
                data = resp.json()
                if not is_valid_eval_result_map(data):
                    raise ValueError("Invalid response")
                return data
            if resp.status_code not in (429, 500, 502, 503):
                raise ValueError("Evaluation failed")
            last_error = ValueError("Evaluation failed")
        except requests.RequestException as e:
            last_error = e
        except (json.JSONDecodeError, ValueError) as e:
            last_error = e

        if attempt < MAX_RETRIES - 1:
            time.sleep(RETRY_DELAYS[attempt])

    raise last_error or ValueError("Evaluation failed")
