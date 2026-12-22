"""Port and use case for local environment discovery."""

from dataclasses import dataclass, field
from typing import Protocol


@dataclass(frozen=True)
class Limitation:
    check: str
    reason: str


@dataclass(frozen=True)
class LocalCapabilities:
    status: str
    executable: str | None = None
    version: str | None = None
    algorithms: dict[str, list[str]] = field(default_factory=dict)
    effective_config: dict[str, str] = field(default_factory=dict)
    limitations: tuple[Limitation, ...] = ()


class SSHCapabilityProvider(Protocol):
    def discover_local_capabilities(self) -> LocalCapabilities: ...


@dataclass(frozen=True)
class EnvironmentReport:
    os: str
    architecture: str
    python_version: str
    openssh: LocalCapabilities
    schema_version: str = "1.0"

    @property
    def exit_code(self) -> int:
        if self.openssh.status == "not_checked":
            return 9
        if self.openssh.status != "available":
            return 4
        return 9 if self.openssh.limitations else 0


def discover_environment(
    provider: SSHCapabilityProvider, os: str, architecture: str, python_version: str
) -> EnvironmentReport:
    if os != "Linux" or architecture not in {"x86_64", "aarch64", "arm64"}:
        capabilities = LocalCapabilities(
            "not_checked",
            limitations=(Limitation("platform", "unsupported_platform"),),
        )
    else:
        capabilities = provider.discover_local_capabilities()
    return EnvironmentReport(os, architecture, python_version, capabilities)
