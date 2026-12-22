"""Evidence-oriented use case for controlled OpenSSH key exchange."""

import re
from dataclasses import dataclass
from datetime import UTC, datetime
from typing import Protocol

from jc_quantumssh.application.remote import Target
from jc_quantumssh.domain.crypto.catalog import CatalogEntry, CryptoCatalog

_EXACT_ALGORITHM = re.compile(r"[A-Za-z0-9][A-Za-z0-9._@+-]{0,63}")


@dataclass(frozen=True)
class NegotiationRequest:
    target: Target
    kex: str
    host_key_algorithm: str

    def __post_init__(self) -> None:
        if not all(
            _EXACT_ALGORITHM.fullmatch(name)
            for name in (self.kex, self.host_key_algorithm)
        ):
            raise ValueError("provide one exact KEX and one exact host-key algorithm")


@dataclass(frozen=True)
class NegotiationAttempt:
    exit_code: int
    limitation: str | None = None
    openssh_exit_code: int | None = None
    selected_kex: str | None = None
    selected_host_key_algorithm: str | None = None
    newkeys_sent: bool = False
    newkeys_received: bool = False
    host_identity_verified: bool = False
    user_authentication: str = "unobserved"


class SSHNegotiationProvider(Protocol):
    def probe(self, request: NegotiationRequest) -> tuple[NegotiationAttempt, ...]: ...


@dataclass(frozen=True)
class NegotiationReport:
    request: NegotiationRequest
    observed_at: str
    catalog_version: str
    attempts: tuple[NegotiationAttempt, ...]
    negotiated_kex: str | None
    classification: CatalogEntry | None
    evidence_level: str | None
    exit_code: int
    schema_version: str = "1.0"


def negotiate(
    provider: SSHNegotiationProvider,
    request: NegotiationRequest,
    catalog: CryptoCatalog,
    *,
    authorized: bool,
) -> NegotiationReport:
    if not authorized:
        raise ValueError("explicit target authorization required")
    attempts = provider.probe(request)
    final = attempts[-1]
    verified = (
        final.exit_code == 0
        and final.selected_kex == request.kex
        and final.selected_host_key_algorithm == request.host_key_algorithm
        and final.newkeys_sent
        and final.newkeys_received
        and final.host_identity_verified
    )
    negotiated = request.kex if verified else None
    return NegotiationReport(
        request,
        datetime.now(UTC).isoformat(),
        catalog.version,
        attempts,
        negotiated,
        catalog.identify("key_exchange", request.kex) if verified else None,
        "E2" if verified else None,
        final.exit_code,
    )
