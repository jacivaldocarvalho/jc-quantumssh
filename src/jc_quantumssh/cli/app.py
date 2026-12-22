"""Command-line entry point."""

import argparse
import json
import platform
from collections.abc import Sequence
from dataclasses import asdict
from pathlib import Path

from jc_quantumssh.application.algorithms import (
    AlgorithmInventory,
    inventory_algorithms,
)
from jc_quantumssh.application.audit import AuditNegotiation, AuditReport, audit_target
from jc_quantumssh.application.environment import (
    EnvironmentReport,
    Limitation,
    discover_environment,
)
from jc_quantumssh.application.negotiation import (
    NegotiationReport,
    NegotiationRequest,
    negotiate,
)
from jc_quantumssh.application.remote import RemoteReport, Target, discover_remote
from jc_quantumssh.domain.crypto.catalog import CatalogEntry
from jc_quantumssh.infrastructure.catalog import CatalogError, load_catalog
from jc_quantumssh.infrastructure.openssh.advertisement import PublicSSHAdvertisement
from jc_quantumssh.infrastructure.openssh.discovery import OpenSSHDiscovery
from jc_quantumssh.infrastructure.openssh.negotiation import OpenSSHNegotiation
from jc_quantumssh.infrastructure.processes.runner import BoundedProcessRunner


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="qssh")
    commands = parser.add_subparsers(dest="command", required=True)
    doctor = commands.add_parser("doctor", help="Inspect the local OpenSSH environment")
    algorithms = commands.add_parser("algorithms", help="List local SSH algorithms")
    discover = commands.add_parser(
        "discover", help="Read one authorized SSH advertisement"
    )
    negotiate_cli = commands.add_parser(
        "negotiate", help="Verify a controlled SSH key exchange"
    )
    audit = commands.add_parser(
        "audit", help="Collect SSH evidence for one authorized endpoint"
    )
    for command in (discover, negotiate_cli, audit):
        command.add_argument("address", help="One IPv4 or IPv6 address")
        command.add_argument("--authorized", action="store_true", required=True)
        command.add_argument("--port", type=int, default=22)
        command.add_argument("--timeout", type=float, default=2.0, metavar="SECONDS")
        command.add_argument("--attempts", type=int, default=1)
    negotiate_cli.add_argument("--kex", required=True)
    negotiate_cli.add_argument("--host-key-algorithm", default="ssh-ed25519")
    negotiate_cli.add_argument("--known-hosts", type=Path, required=True)
    audit.add_argument(
        "--negotiate", action="store_true", help="Request E2 negotiation"
    )
    audit.add_argument("--kex")
    audit.add_argument("--host-key-algorithm")
    audit.add_argument("--known-hosts", type=Path)
    for command in (doctor, algorithms, discover, negotiate_cli, audit):
        command.add_argument("--format", choices=("text", "json"), default="text")
    args = parser.parse_args(argv)
    if args.command == "algorithms":
        return _algorithms(args.format)
    if args.command == "discover":
        try:
            target = Target(args.address, args.port, args.timeout, args.attempts)
        except ValueError as error:
            discover.error(str(error))
        return _remote(target, args.format, args.authorized)
    if args.command == "negotiate":
        try:
            target = Target(args.address, args.port, args.timeout, args.attempts)
            request = NegotiationRequest(target, args.kex, args.host_key_algorithm)
        except ValueError as error:
            negotiate_cli.error(str(error))
        return _negotiation(request, args.known_hosts, args.format, args.authorized)
    if args.command == "audit":
        try:
            target = Target(args.address, args.port, args.timeout, args.attempts)
            exchange = _requested_exchange(
                target,
                args.negotiate,
                args.kex,
                args.host_key_algorithm,
                args.known_hosts,
            )
        except ValueError as error:
            audit.error(str(error))
        return _audit(target, exchange, args.format, args.authorized)
    report = _discover()
    if args.format == "json":
        print(json.dumps({**asdict(report), "exit_code": report.exit_code}, indent=2))
    else:
        _print_report(report)
    return report.exit_code


def _discover() -> EnvironmentReport:
    return discover_environment(
        OpenSSHDiscovery(BoundedProcessRunner()),
        platform.system(),
        platform.machine(),
        platform.python_version(),
    )


def _algorithms(output_format: str) -> int:
    try:
        catalog = load_catalog()
    except CatalogError as error:
        inventory = AlgorithmInventory(
            None, 2, limitations=(Limitation("catalog", str(error)),)
        )
    else:
        inventory = inventory_algorithms(_discover(), catalog)
    if output_format == "json":
        print(json.dumps(asdict(inventory), indent=2))
    else:
        _print_inventory(inventory)
    return inventory.exit_code


def _state(value: bool | None) -> str:
    return {True: "yes", False: "no", None: "unknown"}[value]


def _negotiation_provider(
    request: NegotiationRequest, known_hosts: Path
) -> OpenSSHNegotiation:
    return OpenSSHNegotiation(
        BoundedProcessRunner(timeout=request.target.timeout), known_hosts
    )


def _requested_exchange(
    target: Target,
    requested: bool,
    kex: str | None,
    host_key_algorithm: str | None,
    known_hosts: Path | None,
) -> AuditNegotiation | None:
    if not requested:
        if any(option is not None for option in (kex, host_key_algorithm, known_hosts)):
            raise ValueError("negotiation options require --negotiate")
        return None
    if kex is None or known_hosts is None:
        raise ValueError("--negotiate requires --kex and --known-hosts")
    request = NegotiationRequest(
        target, kex, "ssh-ed25519" if host_key_algorithm is None else host_key_algorithm
    )
    return AuditNegotiation(request, _negotiation_provider(request, known_hosts))


def _audit(
    target: Target,
    exchange: AuditNegotiation | None,
    output_format: str,
    authorized: bool,
) -> int:
    try:
        catalog = load_catalog()
    except CatalogError as error:
        return _catalog_error(error, output_format)
    report = audit_target(
        _discover(),
        PublicSSHAdvertisement(),
        target,
        catalog,
        authorized=authorized,
        exchange=exchange,
    )
    if output_format == "json":
        print(json.dumps(asdict(report), indent=2))
    else:
        _print_audit(report)
    return report.exit_code


def _print_audit(report: AuditReport) -> None:
    print(f"Audit: {report.status} (exit {report.exit_code})")
    print(f"Target: {report.target.address}, port {report.target.port}")
    print("\nLocal environment and catalog classification (doctor and algorithms)")
    _print_platform(report.doctor)
    _print_inventory(report.algorithms)
    print(f"Local diagnostics exit: {report.algorithms.exit_code}")
    print("\nPublic advertisement (discovery transport)")
    _print_advertisement(report.discovery, include_classification=True)
    print(f"Discovery exit: {report.discovery.exit_code}")
    if report.negotiation is not None:
        print("\nManaged OpenSSH exchange (independent negotiation transport)")
        _print_exchange(report.negotiation, include_classification=True)
        print(f"Negotiation exit: {report.negotiation.exit_code}")
    else:
        print("\nNegotiation: not requested")


def _negotiation(
    request: NegotiationRequest, known_hosts: Path, output_format: str, authorized: bool
) -> int:
    try:
        catalog = load_catalog()
    except CatalogError as error:
        return _catalog_error(error, output_format)
    provider = _negotiation_provider(request, known_hosts)
    report = negotiate(provider, request, catalog, authorized=authorized)
    if output_format == "json":
        print(json.dumps(asdict(report), indent=2))
    else:
        print(f"Target: {request.target.address}, port {request.target.port}")
        _print_exchange(report)
    return report.exit_code


def _catalog_error(error: CatalogError, output_format: str) -> int:
    if output_format == "json":
        print(
            json.dumps({"schema_version": "1.0", "exit_code": 2, "error": str(error)})
        )
    else:
        print(f"Catalog unavailable ({error})")
    return 2


def _remote(target: Target, output_format: str, authorized: bool) -> int:
    try:
        catalog = load_catalog()
    except CatalogError as error:
        return _catalog_error(error, output_format)
    report = discover_remote(
        PublicSSHAdvertisement(), target, catalog, authorized=authorized
    )
    if output_format == "json":
        print(json.dumps(asdict(report), indent=2))
    else:
        print(f"Target: {target.address}, port {target.port}")
        _print_advertisement(report)
    return report.exit_code


def _print_advertisement(
    report: RemoteReport, *, include_classification: bool = False
) -> None:
    print(f"TCP connected: {_state(report.attempts[-1].tcp_connected)}")
    print(f"Identification: {report.banner or 'unobserved'}")
    for number, attempt in enumerate(report.attempts, start=1):
        if attempt.limitation:
            print(f"Attempt {number}: {attempt.limitation}")
    if report.advertised is not None:
        print("E1: Unauthenticated server advertisement")
        for field, names in report.advertised.items():
            if include_classification:
                values = ", ".join(
                    f"{name.identifier} "
                    f"[{_classification(name.classification, name.identifier)}]"
                    if not name.protocol_marker
                    else f"{name.identifier} [protocol marker]"
                    for name in names
                )
            else:
                values = ", ".join(name.identifier for name in names)
            print(f"  {field}: {values}")
    print("Host identity, authentication and negotiation: unverified")


def _print_exchange(
    report: NegotiationReport, *, include_classification: bool = False
) -> None:
    for number, attempt in enumerate(report.attempts, start=1):
        print(f"Attempt {number}: {attempt.limitation or 'verified exchange'}")
        print(f"  KEX selected: {attempt.selected_kex or 'unobserved'}")
        if include_classification:
            host_algorithm = attempt.selected_host_key_algorithm or "unobserved"
            print(f"  Host-key algorithm: {host_algorithm}")
        print(f"  NEWKEYS sent: {_state(attempt.newkeys_sent)}")
        print(f"  NEWKEYS received: {_state(attempt.newkeys_received)}")
        print(f"  Host identity verified: {_state(attempt.host_identity_verified)}")
        print(f"  User authentication: {attempt.user_authentication}")
        if include_classification and attempt.openssh_exit_code is not None:
            print(f"  OpenSSH exit: {attempt.openssh_exit_code}")
    print(f"Negotiated KEX: {report.negotiated_kex or 'unverified'}")
    if include_classification and report.negotiated_kex is not None:
        classification = _classification(report.classification, report.negotiated_kex)
        print(f"Classification: {classification}")
    print(f"Evidence: {report.evidence_level or 'none'}")


def _classification(entry: CatalogEntry | None, identifier: str) -> str:
    if entry is None:
        return "unknown"
    label = f"{entry.family}, {entry.implementation_status}, {entry.lifecycle}"
    if entry.name != identifier:
        label += f", alias of {entry.name}"
    return label


def _print_inventory(inventory: AlgorithmInventory) -> None:
    print(f"Catalog: {inventory.catalog_version or 'unavailable'}")
    print(f"OpenSSH: {inventory.openssh_version or 'unverified'}")
    print("Remote advertisement, negotiation and authentication: not collected")
    if inventory.local_key_formats is not None:
        print(f"Local key formats: {', '.join(inventory.local_key_formats)}")
    for row in inventory.algorithms:
        label = _classification(row.classification, row.identifier)
        options = ", ".join(
            f"{option}={_state(enabled)}"
            for option, enabled in row.effective_configuration.items()
        )
        print(
            f"{row.category} {row.identifier} [{label}] "
            f"local={_state(row.local_supported)}; managed: {options}"
        )
    for limitation in inventory.limitations:
        print(f"Limitation: {limitation.check} ({limitation.reason})")


def _print_platform(report: EnvironmentReport) -> None:
    ssh = report.openssh
    print(
        f"Platform: {report.os} {report.architecture} (Python {report.python_version})"
    )
    print(f"OpenSSH dependency: {ssh.status}")
    if ssh.executable:
        print(f"  Executable: {ssh.executable}")
    if ssh.version:
        print(f"  Version: {ssh.version}")


def _print_report(report: EnvironmentReport) -> None:
    _print_platform(report)
    ssh = report.openssh
    for query, algorithms in ssh.algorithms.items():
        print(f"  {query}: {', '.join(algorithms)}")
    if ssh.effective_config:
        print("Effective managed SSH configuration:")
        for key, value in ssh.effective_config.items():
            print(f"  {key}={value}")
    for limitation in ssh.limitations:
        print(f"Limitation: {limitation.check} ({limitation.reason})")
