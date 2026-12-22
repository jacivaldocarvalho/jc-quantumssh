"""Compose single-endpoint evidence without promoting it across transports."""

from dataclasses import dataclass

from jc_quantumssh.application.algorithms import (
    AlgorithmInventory,
    inventory_algorithms,
)
from jc_quantumssh.application.environment import EnvironmentReport
from jc_quantumssh.application.negotiation import (
    NegotiationReport,
    NegotiationRequest,
    SSHNegotiationProvider,
    negotiate,
)
from jc_quantumssh.application.remote import (
    RemoteReport,
    SSHDiscoveryProvider,
    Target,
    discover_remote,
)
from jc_quantumssh.domain.crypto.catalog import CryptoCatalog


@dataclass(frozen=True)
class AuditNegotiation:
    request: NegotiationRequest
    provider: SSHNegotiationProvider


@dataclass(frozen=True)
class AuditLimitation:
    stage: str
    reason: str
    check: str | None = None
    attempt: int | None = None


@dataclass(frozen=True)
class EvidenceOrigin:
    source: str
    transport: str | None = None


@dataclass(frozen=True)
class AuditReport:
    target: Target
    catalog_version: str
    doctor: EnvironmentReport
    algorithms: AlgorithmInventory
    discovery: RemoteReport
    negotiation: NegotiationReport | None
    origins: dict[str, EvidenceOrigin]
    limitations: tuple[AuditLimitation, ...]
    status: str
    exit_code: int
    schema_version: str = "1.0"


def audit_target(
    environment: EnvironmentReport,
    discovery_provider: SSHDiscoveryProvider,
    target: Target,
    catalog: CryptoCatalog,
    *,
    authorized: bool,
    exchange: AuditNegotiation | None = None,
) -> AuditReport:
    if not authorized:
        raise ValueError("explicit target authorization required")
    if exchange is not None and exchange.request.target != target:
        raise ValueError("discovery and negotiation targets must match")

    algorithms = inventory_algorithms(environment, catalog)
    discovery = discover_remote(
        discovery_provider, target, catalog, authorized=authorized
    )
    negotiation = (
        negotiate(exchange.provider, exchange.request, catalog, authorized=authorized)
        if exchange is not None
        else None
    )
    origins = {
        "doctor": EvidenceOrigin("local_environment_and_managed_openssh"),
        "algorithms": EvidenceOrigin("doctor_observations_and_packaged_catalog"),
        "discovery": EvidenceOrigin(
            "public_ssh_identification_and_kexinit", "discovery"
        ),
    }
    limitations = [
        AuditLimitation("doctor", limit.reason, check=limit.check)
        for limit in environment.openssh.limitations
    ]
    limitations.extend(
        AuditLimitation("discovery", result.limitation, attempt=number)
        for number, result in enumerate(discovery.attempts, start=1)
        if result.limitation is not None
    )
    if negotiation is not None:
        origins["negotiation"] = EvidenceOrigin("managed_openssh_trace", "negotiation")
        limitations.extend(
            AuditLimitation("negotiation", result.limitation, attempt=number)
            for number, result in enumerate(negotiation.attempts, start=1)
            if result.limitation is not None
        )

    if negotiation is not None and negotiation.exit_code != 0:
        exit_code = negotiation.exit_code
    elif discovery.exit_code != 0 and negotiation is None:
        exit_code = discovery.exit_code
    else:
        exit_code = 9 if environment.exit_code or discovery.exit_code else 0

    has_results = (
        environment.openssh.status == "available"
        or discovery.banner is not None
        or any(attempt.tcp_connected for attempt in discovery.attempts)
        or (
            negotiation is not None
            and any(
                attempt.selected_kex is not None for attempt in negotiation.attempts
            )
        )
    )
    status = "complete" if exit_code == 0 else "partial" if has_results else "failed"
    return AuditReport(
        target,
        catalog.version,
        environment,
        algorithms,
        discovery,
        negotiation,
        origins,
        tuple(limitations),
        status,
        exit_code,
    )
