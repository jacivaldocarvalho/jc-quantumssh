"""Authorized, single-endpoint SSH advertisement discovery."""

from dataclasses import dataclass
from datetime import UTC, datetime
from ipaddress import IPv4Address, IPv6Address, ip_address
from typing import Protocol

from jc_quantumssh.domain.crypto.catalog import CatalogEntry, CryptoCatalog

PROPOSAL_CATEGORIES = {
    "kex": "key_exchange",
    "host_key": "signature",
    "cipher_client_to_server": "cipher",
    "cipher_server_to_client": "cipher",
    "mac_client_to_server": "integrity",
    "mac_server_to_client": "integrity",
    "compression_client_to_server": None,
    "compression_server_to_client": None,
}
_KEX_MARKERS = {
    "ext-info-c",
    "ext-info-s",
    "kex-strict-c-v00@openssh.com",
    "kex-strict-s-v00@openssh.com",
}


@dataclass(frozen=True)
class Target:
    address: str
    port: int
    timeout: float
    attempts: int

    def __post_init__(self) -> None:
        try:
            ip = ip_address(self.address)
        except ValueError as error:
            raise ValueError("target must be a single IPv4 or IPv6 address") from error
        if (
            ip.is_unspecified
            or ip.is_multicast
            or isinstance(ip, IPv4Address)
            and ip == IPv4Address("255.255.255.255")
            or isinstance(ip, IPv6Address)
            and (ip.scope_id or ip.is_link_local or ip.ipv4_mapped)
        ):
            raise ValueError("target must be an unscoped unicast address")
        if not 1 <= self.port <= 65535:
            raise ValueError("port must be between 1 and 65535")
        if not 0.1 <= self.timeout <= 10.0:
            raise ValueError("timeout must be between 0.1 and 10 seconds")
        if not 1 <= self.attempts <= 3:
            raise ValueError("attempts must be between 1 and 3")
        object.__setattr__(self, "address", str(ip))


@dataclass(frozen=True)
class Attempt:
    tcp_connected: bool
    limitation: str | None


@dataclass(frozen=True)
class Advertisement:
    attempt: Attempt
    banner: str | None = None
    protocol_version: str | None = None
    proposals: dict[str, tuple[str, ...]] | None = None


class SSHDiscoveryProvider(Protocol):
    def probe(self, target: Target) -> Advertisement: ...


@dataclass(frozen=True)
class AdvertisedName:
    identifier: str
    protocol_marker: bool
    classification: CatalogEntry | None


@dataclass(frozen=True)
class RemoteReport:
    target: Target
    observed_at: str
    attempts: tuple[Attempt, ...]
    banner: str | None
    protocol_version: str | None
    catalog_version: str
    advertised: dict[str, tuple[AdvertisedName, ...]] | None
    evidence_level: str | None
    exit_code: int
    host_identity_verified: bool = False
    local_supported: None = None
    negotiated: None = None
    user_authentication: None = None
    schema_version: str = "1.0"


def discover_remote(
    provider: SSHDiscoveryProvider,
    target: Target,
    catalog: CryptoCatalog,
    *,
    authorized: bool,
) -> RemoteReport:
    if not authorized:
        raise ValueError("explicit target authorization required")

    attempts: list[Attempt] = []
    observation = Advertisement(Attempt(False, "not_attempted"))
    for _ in range(target.attempts):
        observation = provider.probe(target)
        attempts.append(observation.attempt)
        if observation.attempt.tcp_connected:
            break

    advertised = None
    if observation.proposals is not None:
        advertised = {
            field: tuple(
                AdvertisedName(
                    name,
                    field == "kex" and name in _KEX_MARKERS,
                    catalog.identify(category, name) if category is not None else None,
                )
                for name in observation.proposals[field]
            )
            for field, category in PROPOSAL_CATEGORIES.items()
        }
    return RemoteReport(
        target,
        datetime.now(UTC).isoformat(),
        tuple(attempts),
        observation.banner,
        observation.protocol_version,
        catalog.version,
        advertised,
        "E1" if advertised is not None else None,
        0 if advertised is not None else 9 if observation.attempt.tcp_connected else 5,
    )
