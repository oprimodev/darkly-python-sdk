# Nightly Python SDK

Feature flag SDK for Python applications.

## Installation

```bash
pip install nightly-client
```

## Usage

```python
from nightly import NightlyClient

client = NightlyClient(
    sdk_key="your-sdk-key",
    fallbacks={"my-flag": {"value": False, "variant": "off"}},
)

client.identify("user-123", {"plan": "premium", "country": "BR"})

flags = client.evaluate(["feature-x", "hero-banner"])
enabled = client.get_flag("feature-x")
```

## Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `sdk_key` | str | required | Environment SDK key |
| `base_url` | str | `https://api.nightly.dev` | API base URL |
| `cache_ttl` | int | 60 | Cache TTL in seconds |
| `fallbacks` | dict | `{}` | Values when offline |
| `bootstrap` | dict | None | Initial values (e.g. from server) |
| `timeout` | int | 10 | Request timeout in seconds |
| `circuit_breaker` | dict | None | `failure_threshold`, `cooldown_seconds`, `enabled` |
