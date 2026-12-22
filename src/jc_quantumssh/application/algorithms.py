"""Combine local observations and catalog metadata without inferring remote use."""

from dataclasses import dataclass, field

from jc_quantumssh.application.environment import EnvironmentReport, Limitation
from jc_quantumssh.domain.crypto.catalog import CatalogEntry, CryptoCatalog

_SOURCES = (
    ("key_exchange", "kex", ("kexalgorithms",)),
    ("signature", "sig", ("hostkeyalgorithms", "pubkeyacceptedalgorithms")),
    ("cipher", "cipher", ("ciphers",)),
    ("integrity", "mac", ("macs",)),
)


@dataclass(frozen=True)
class AlgorithmObservation:
    identifier: str
    category: str
    local_supported: bool | None
    effective_configuration: dict[str, bool | None]
    classification: CatalogEntry | None


@dataclass(frozen=True)
class AlgorithmInventory:
    catalog_version: str | None
    exit_code: int
    openssh_version: str | None = None
    local_key_formats: list[str] | None = None
    algorithms: tuple[AlgorithmObservation, ...] = ()
    limitations: tuple[Limitation, ...] = ()
    remote_evidence: dict[str, None] = field(
        default_factory=lambda: {
            "advertised": None,
            "negotiated": None,
            "authentication": None,
        }
    )
    schema_version: str = "1.0"


def inventory_algorithms(
    report: EnvironmentReport, catalog: CryptoCatalog
) -> AlgorithmInventory:
    ssh = report.openssh
    observations = []
    for category, query, fields in _SOURCES:
        supported = ssh.algorithms.get(query)
        effective = {
            key: ssh.effective_config[key].split(",")
            if key in ssh.effective_config
            else None
            for key in fields
        }
        # Alias matching enriches metadata and leaves observations exact.
        names = dict.fromkeys(
            [
                *(supported or []),
                *(name for values in effective.values() for name in values or []),
            ]
        )
        for name in names:
            observations.append(
                AlgorithmObservation(
                    name,
                    category,
                    name in supported if supported is not None else None,
                    {
                        key: name in values if values is not None else None
                        for key, values in effective.items()
                    },
                    catalog.identify(category, name),
                )
            )
    return AlgorithmInventory(
        catalog.version,
        report.exit_code,
        ssh.version,
        ssh.algorithms.get("key"),
        tuple(observations),
        ssh.limitations,
    )
