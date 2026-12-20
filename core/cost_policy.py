"""Enforce a strict zero-mandatory-cost policy for pluggable studio providers.

This module deliberately uses only the Python standard library. It does not
connect to providers or infer that a free trial is permanently free.
"""
from dataclasses import dataclass
from typing import Iterable, Optional


ALLOWED_COST_CLASSES = frozenset({"free", "local"})


@dataclass(frozen=True)
class ProviderSpec:
    """A provider capability declaration; metadata only, never a secret."""

    provider_id: str
    capabilities: tuple[str, ...]
    cost_class: str
    requires_network: bool = False
    requires_credentials: bool = False
    notes: str = ""

    def __post_init__(self):
        if not self.provider_id or not self.provider_id.strip():
            raise ValueError("provider_id is required")
        if self.cost_class not in {"local", "free", "freemium", "paid", "unknown"}:
            raise ValueError("unsupported cost_class")
        if not self.capabilities:
            raise ValueError("at least one capability is required")


@dataclass(frozen=True)
class ProviderDecision:
    allowed: bool
    provider_id: str
    reason: str


@dataclass(frozen=True)
class ZeroCostPolicy:
    """Only providers with no payment requirement are eligible.

    Freemium services are intentionally blocked: their free quota may expire,
    change, or require billing activation. A user must not be charged by
    surprise. 'free' still means subject to the provider's published limits.
    """

    allow_network: bool = True
    allow_credentials: bool = False

    def evaluate(self, provider: ProviderSpec) -> ProviderDecision:
        if provider.cost_class not in ALLOWED_COST_CLASSES:
            return ProviderDecision(
                False, provider.provider_id,
                "blocked_by_zero_cost_policy: provider is not guaranteed free",
            )
        if provider.requires_network and not self.allow_network:
            return ProviderDecision(
                False, provider.provider_id,
                "blocked_by_runtime_policy: network access is disabled",
            )
        if provider.requires_credentials and not self.allow_credentials:
            return ProviderDecision(
                False, provider.provider_id,
                "blocked_by_runtime_policy: credentials are disabled",
            )
        return ProviderDecision(
            True, provider.provider_id,
            "eligible: no payment requirement declared; provider limits still apply",
        )


def evaluate_all(
    providers: Iterable[ProviderSpec],
    policy: Optional[ZeroCostPolicy] = None,
) -> list[ProviderDecision]:
    """Evaluate providers in input order without making network/API calls."""
    active_policy = policy or ZeroCostPolicy()
    return [active_policy.evaluate(provider) for provider in providers]
