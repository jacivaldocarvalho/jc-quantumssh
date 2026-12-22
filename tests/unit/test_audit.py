import json

import pytest

from jc_quantumssh.application.audit import AuditNegotiation, audit_target
from jc_quantumssh.application.environment import (
    EnvironmentReport,
    Limitation,
    LocalCapabilities,
)
from jc_quantumssh.application.negotiation import NegotiationAttempt, NegotiationRequest
from jc_quantumssh.application.remote import (
    PROPOSAL_CATEGORIES,
    Advertisement,
    Attempt,
    Target,
)
from jc_quantumssh.cli import app
from jc_quantumssh.infrastructure.catalog import CatalogError, load_catalog

ADDRESS = "192.0.2.10"
ADVERTISED = "curve25519-sha256"
NEGOTIATED = "mlkem768x25519-sha256"


class DiscoveryFixture:
    def __init__(self) -> None:
        self.calls: list[Target] = []
        self.result = Advertisement(
            Attempt(True, None),
            "SSH-2.0-fixture",
            "2.0",
            dict.fromkeys(PROPOSAL_CATEGORIES, ())
            | {
                "kex": (ADVERTISED, "ext-info-s"),
                "host_key": ("ssh-ed25519",),
            },
        )

    def probe(self, target: Target) -> Advertisement:
        self.calls.append(target)
        return self.result


class NegotiationFixture:
    def __init__(self) -> None:
        self.calls: list[NegotiationRequest] = []
        self.result = (
            NegotiationAttempt(
                0,
                openssh_exit_code=255,
                selected_kex=NEGOTIATED,
                selected_host_key_algorithm="ssh-ed25519",
                newkeys_sent=True,
                newkeys_received=True,
                host_identity_verified=True,
                user_authentication="denied",
            ),
        )

    def probe(self, request: NegotiationRequest) -> tuple[NegotiationAttempt, ...]:
        self.calls.append(request)
        return self.result


def environment() -> EnvironmentReport:
    return EnvironmentReport(
        "Linux",
        "x86_64",
        "3.12",
        LocalCapabilities(
            "available",
            "/usr/bin/ssh",
            "9.6p1",
            {"kex": [ADVERTISED], "key": ["ssh-ed25519"]},
            {"kexalgorithms": ADVERTISED},
        ),
    )


@pytest.fixture
def probes(
    monkeypatch: pytest.MonkeyPatch,
) -> tuple[DiscoveryFixture, NegotiationFixture, list[str]]:
    discovery = DiscoveryFixture()
    negotiation = NegotiationFixture()
    local_calls: list[str] = []

    def local() -> EnvironmentReport:
        local_calls.append("doctor")
        return environment()

    monkeypatch.setattr(app, "_discover", local)
    monkeypatch.setattr(app, "PublicSSHAdvertisement", lambda: discovery)
    monkeypatch.setattr(app, "_negotiation_provider", lambda *_: negotiation)
    return discovery, negotiation, local_calls


def test_audit_defaults_to_e1(
    probes: tuple[DiscoveryFixture, NegotiationFixture, list[str]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    discovery, negotiation, local_calls = probes
    assert app.main(["audit", ADDRESS, "--authorized", "--format", "json"]) == 0
    report = json.loads(capsys.readouterr().out)
    assert len(discovery.calls) == 1
    assert local_calls == ["doctor"] and not negotiation.calls
    assert report["exit_code"] == 0 and report["status"] == "complete"
    assert report["negotiation"] is None and "negotiation" not in report["origins"]
    assert report["doctor"]["openssh"]["version"] == "9.6p1"
    assert report["algorithms"]["algorithms"][0]["local_supported"] is True
    assert report["discovery"]["evidence_level"] == "E1"
    assert report["discovery"]["host_identity_verified"] is False
    assert report["discovery"]["negotiated"] is None


def test_audit_keeps_e1_and_e2_on_independent_transports(
    probes: tuple[DiscoveryFixture, NegotiationFixture, list[str]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    discovery, negotiation, _ = probes
    assert (
        app.main(
            [
                "audit",
                ADDRESS,
                "--authorized",
                "--negotiate",
                "--kex",
                NEGOTIATED,
                "--known-hosts",
                "/local/private/fixture",
                "--port",
                "2222",
                "--format",
                "json",
            ]
        )
        == 0
    )
    raw = capsys.readouterr().out
    report = json.loads(raw)
    assert "private/fixture" not in raw
    assert discovery.calls == [negotiation.calls[0].target]
    assert report["origins"]["discovery"]["transport"] == "discovery"
    assert report["origins"]["negotiation"]["transport"] == "negotiation"
    assert report["discovery"]["advertised"]["kex"][0]["identifier"] == ADVERTISED
    assert report["discovery"]["host_identity_verified"] is False
    assert report["negotiation"]["negotiated_kex"] == NEGOTIATED
    assert report["negotiation"]["classification"]["family"] == "hybrid"
    assert report["negotiation"]["evidence_level"] == "E2"
    assert report["negotiation"]["attempts"][0]["user_authentication"] == "denied"


@pytest.mark.parametrize("code", [5, 7, 8, 9])
def test_e2_failure_preserves_e1_and_stage_status(code: int) -> None:
    discovery, negotiation = DiscoveryFixture(), NegotiationFixture()
    target = Target(ADDRESS, 22, 2, 1)
    negotiation.result = (
        NegotiationAttempt(code, "test_failure", selected_kex=NEGOTIATED),
    )
    report = audit_target(
        environment(),
        discovery,
        target,
        load_catalog(),
        authorized=True,
        exchange=AuditNegotiation(
            NegotiationRequest(target, NEGOTIATED, "ssh-ed25519"), negotiation
        ),
    )
    assert report.exit_code == code and report.status == "partial"
    assert report.discovery.evidence_level == "E1"
    assert report.negotiation is not None and report.negotiation.evidence_level is None
    assert (report.limitations[0].stage, report.limitations[0].reason) == (
        "negotiation",
        "test_failure",
    )


def test_failed_e1_does_not_purge_valid_independent_e2() -> None:
    discovery, negotiation = DiscoveryFixture(), NegotiationFixture()
    discovery.result = Advertisement(Attempt(False, "timeout"))
    target = Target(ADDRESS, 22, 2, 2)
    report = audit_target(
        environment(),
        discovery,
        target,
        load_catalog(),
        authorized=True,
        exchange=AuditNegotiation(
            NegotiationRequest(target, NEGOTIATED, "ssh-ed25519"), negotiation
        ),
    )
    assert report.exit_code == 9 and report.status == "partial"
    assert report.discovery.evidence_level is None
    assert report.negotiation is not None and report.negotiation.evidence_level == "E2"
    assert [limit.attempt for limit in report.limitations] == [1, 2]


def test_no_local_dependency_keeps_e1() -> None:
    local = EnvironmentReport(
        "Linux",
        "x86_64",
        "3.12",
        LocalCapabilities(
            "missing",
            limitations=(Limitation("openssh", "executable_missing"),),
        ),
    )
    target = Target(ADDRESS, 22, 2, 1)
    report = audit_target(
        local, DiscoveryFixture(), target, load_catalog(), authorized=True
    )
    assert report.algorithms.exit_code == 4 and report.exit_code == 9
    assert report.status == "partial" and report.discovery.evidence_level == "E1"
    assert [(limit.stage, limit.check) for limit in report.limitations] == [
        ("doctor", "openssh")
    ]


def test_no_evidence_reports_failure() -> None:
    local = EnvironmentReport("Linux", "x86_64", "3.12", LocalCapabilities("missing"))
    discovery = DiscoveryFixture()
    discovery.result = Advertisement(Attempt(False, "connection_refused"))
    report = audit_target(
        local,
        discovery,
        Target(ADDRESS, 22, 2, 1),
        load_catalog(),
        authorized=True,
    )
    assert report.status == "failed" and report.exit_code == 5


def test_text_output_classifies_each_transport(
    probes: tuple[DiscoveryFixture, NegotiationFixture, list[str]],
    capsys: pytest.CaptureFixture[str],
) -> None:
    base = ["audit", ADDRESS, "--authorized"]
    assert app.main(base) == 0
    default_text = capsys.readouterr().out
    assert "Negotiation: not requested" in default_text
    assert (
        f"{ADVERTISED} [classical" in default_text
        and "ext-info-s [protocol marker]" in default_text
    )
    assert (
        app.main(
            [*base, "--negotiate", "--kex", NEGOTIATED, "--known-hosts", "fixture"]
        )
        == 0
    )
    text = capsys.readouterr().out
    assert "Public advertisement (discovery transport)" in text
    assert "Managed OpenSSH exchange (independent negotiation transport)" in text
    assert f"Negotiated KEX: {NEGOTIATED}" in text
    assert "Classification: hybrid" in text and "User authentication: denied" in text


@pytest.mark.parametrize(
    "flags",
    [
        [],
        ["--authorized", "--kex", NEGOTIATED],
        ["--authorized", "--known-hosts", "fixture"],
        ["--authorized", "--host-key-algorithm", "ssh-ed25519"],
        ["--authorized", "--negotiate", "--known-hosts", "fixture"],
        ["--authorized", "--negotiate", "--kex", NEGOTIATED],
        [
            "--authorized",
            "--negotiate",
            "--kex",
            f"{NEGOTIATED},{ADVERTISED}",
            "--known-hosts",
            "fixture",
        ],
        ["--authorized", "--attempts", "4"],
    ],
)
def test_audit_cli_rejects_incomplete_or_unauthorized_input(
    probes: tuple[DiscoveryFixture, NegotiationFixture, list[str]], flags: list[str]
) -> None:
    discovery, negotiation, local_calls = probes
    with pytest.raises(SystemExit) as result:
        app.main(["audit", ADDRESS, *flags])
    assert result.value.code == 2
    assert not local_calls and not discovery.calls and not negotiation.calls


def test_application_rejects_different_endpoint_or_missing_authorization() -> None:
    discovery, negotiation = DiscoveryFixture(), NegotiationFixture()
    target = Target(ADDRESS, 22, 2, 1)
    other = Target(ADDRESS, 2222, 2, 1)
    with pytest.raises(ValueError, match="targets must match"):
        audit_target(
            environment(),
            discovery,
            target,
            load_catalog(),
            authorized=True,
            exchange=AuditNegotiation(
                NegotiationRequest(other, NEGOTIATED, "ssh-ed25519"), negotiation
            ),
        )
    with pytest.raises(ValueError, match="authorization"):
        audit_target(environment(), discovery, target, load_catalog(), authorized=False)
    assert not discovery.calls and not negotiation.calls


def test_invalid_catalog_stops_all_audit_probes(
    probes: tuple[DiscoveryFixture, NegotiationFixture, list[str]],
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    discovery, negotiation, local_calls = probes

    def fail_catalog() -> None:
        raise CatalogError("catalog_unreadable")

    monkeypatch.setattr(app, "load_catalog", fail_catalog)
    assert app.main(["audit", ADDRESS, "--authorized", "--format", "json"]) == 2
    assert json.loads(capsys.readouterr().out)["error"] == "catalog_unreadable"
    assert not local_calls and not discovery.calls and not negotiation.calls
