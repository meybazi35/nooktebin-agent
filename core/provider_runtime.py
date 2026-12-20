"""Provider classification for the no-mandatory-payment runtime.

Only loopback-hosted model endpoints are trusted as local automatically.
Remote endpoints are unknown unless a future audited adapter declares otherwise.
"""
from urllib.parse import urlparse

from core.cost_policy import ProviderSpec, ZeroCostPolicy


def classify_endpoint(provider_id: str, endpoint: str, capability: str,
                      requires_credentials: bool = False) -> ProviderSpec:
    parsed = urlparse((endpoint or "").strip())
    host = (parsed.hostname or "").lower()
    is_loopback = host in {"localhost", "127.0.0.1", "::1"}
    return ProviderSpec(
        provider_id=provider_id,
        capabilities=(capability,),
        cost_class="local" if is_loopback else "unknown",
        requires_network=not is_loopback,
        requires_credentials=requires_credentials,
        notes="loopback endpoint" if is_loopback else "remote endpoint not cost-audited",
    )


def evaluate_runtime_endpoint(provider_id: str, endpoint: str, capability: str,
                              requires_credentials: bool = False,
                              policy: ZeroCostPolicy | None = None):
    spec = classify_endpoint(provider_id, endpoint, capability, requires_credentials)
    return (policy or ZeroCostPolicy()).evaluate(spec)
