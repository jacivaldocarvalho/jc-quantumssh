import json
from collections.abc import Callable
from pathlib import Path

import pytest

from jc_quantumssh.application.negotiation import NegotiationRequest, negotiate
from jc_quantumssh.application.ports.process import ProcessFailure, ProcessResult
from jc_quantumssh.application.remote import Target
from jc_quantumssh.cli import app
from jc_quantumssh.infrastructure import catalog
from jc_quantumssh.infrastructure.openssh import negotiation
from jc_quantumssh.infrastructure.processes.runner import BoundedProcessRunner

_KEX = "mlkem768x25519-sha256"
_HOST = "192.0.2.10"
_ENDPOINT = f"[{_HOST}]:2222"
_PIN = f"{_ENDPOINT} ssh-ed25519 AAAA test-controllable-public-key\n"
_REFUSED = f"ssh: connect to host {_HOST} port 2222: Connection refused"


def _request(attempts: int = 1) -> NegotiationRequest:
    return NegotiationRequest(Target(_HOST, 2222, 2.0, attempts), _KEX, "ssh-ed25519")


def _tag(source: str, message: str, pid: int = 14) -> str:
    return f"debug1: {source}():123 (bin=/usr/bin/ssh, pid={pid}): {message}"


def _trace(snapshot: Path) -> str:
    return "\r\n".join(
        (
            _tag("kex.c:choose_kex", f"kex: algorithm: {_KEX}"),
            _tag("kex.c:choose_hostkeyalg", "kex: host key algorithm: ssh-ed25519"),
            _tag(
                "sshconnect.c:check_host_key",
                f"Host '{_ENDPOINT}' is known and matches the ED25519 host key.",
            ),
            _tag("sshconnect.c:check_host_key", f"Found key in {snapshot}:1"),
            _tag("kex.c:kex_send_newkeys", "SSH2_MSG_NEWKEYS sent"),
            _tag("kex.c:kex_input_newkeys", "SSH2_MSG_NEWKEYS received"),
            f"qssh-probe@{_HOST}: Permission denied (publickey).",
        )
    )


class ReplayRunner:
    def __init__(self, *results: ProcessResult | ProcessFailure) -> None:
        self.results = iter(results)
        self.arguments: list[tuple[str, ...]] = []
        self.snapshots: list[Path] = []

    def run_with_status(
        self, executable: Path, arguments: tuple[str, ...]
    ) -> ProcessResult:
        assert executable == Path("/usr/bin/ssh")
        self.arguments.append(arguments)
        pin_option = next(
            arg for arg in arguments if arg.startswith("UserKnownHostsFile=")
        )
        snapshot = Path(pin_option.partition("=")[2])
        self.snapshots.append(snapshot)
        assert snapshot.read_text() == f"{_ENDPOINT} ssh-ed25519 AAAA\n"
        result = next(self.results, None)
        if isinstance(result, ProcessFailure):
            raise result
        return (
            result if result is not None else ProcessResult(_trace(snapshot), "", 255)
        )


@pytest.fixture
def pinfile(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setattr(negotiation, "_trusted_status", lambda _: "available")
    path = tmp_path / "pins"
    path.write_text("# Trusted local fixture\n" + _PIN)
    path.chmod(0o600)
    return path


def test_cli_proves_exchange_without_user_authentication(
    pinfile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = ReplayRunner()
    monkeypatch.setattr(app, "BoundedProcessRunner", lambda **_: runner)
    assert (
        app.main(
            [
                "negotiate",
                _HOST,
                "--authorized",
                "--port",
                "2222",
                "--kex",
                _KEX,
                "--known-hosts",
                str(pinfile),
                "--format",
                "json",
            ]
        )
        == 0
    )
    output = capsys.readouterr().out
    report = json.loads(output)
    assert report["evidence_level"] == "E2" and report["negotiated_kex"] == _KEX
    assert report["attempts"][0]["openssh_exit_code"] == 255
    assert report["attempts"][0]["user_authentication"] == "denied"
    assert str(pinfile) not in output and "AAAA" not in output
    assert not runner.snapshots[0].exists()
    command = runner.arguments[0]
    assert command[-2:] == ("--", _HOST)
    assert command[:6] == ("-F", "none", "-N", "-T", "-n", "-E")
    for option in (
        "ControlPath=none",
        "ControlMaster=no",
        "ClearAllForwardings=yes",
        "ForwardAgent=no",
        "ForwardX11=no",
        "StrictHostKeyChecking=yes",
        "GlobalKnownHostsFile=none",
        "KnownHostsCommand=none",
        "VerifyHostKeyDNS=no",
        "PasswordAuthentication=no",
        "PubkeyAuthentication=no",
        "IdentityFile=none",
        "PreferredAuthentications=none",
        f"KexAlgorithms={_KEX}",
    ):
        assert option in command


@pytest.mark.parametrize(
    ("change", "native", "reason"),
    [
        (
            lambda trace: trace.replace(
                "SSH2_MSG_NEWKEYS received", "expecting NEWKEYS"
            ),
            255,
            "incomplete_exchange_evidence",
        ),
        (lambda trace: trace + "\npeer output", 255, "incomplete_exchange_evidence"),
        (
            lambda trace: trace.replace(_KEX, "curve25519-sha256"),
            255,
            "incomplete_exchange_evidence",
        ),
        (
            lambda trace: trace.replace("known and matches", "unverified"),
            255,
            "incomplete_exchange_evidence",
        ),
        (
            lambda trace: trace.replace("pid=14", "pid=15", 1),
            255,
            "incomplete_exchange_evidence",
        ),
        (lambda trace: trace, 0, "unexpected_authentication"),
        (
            lambda trace: (
                trace
                + "\n"
                + _tag("sshconnect2.c:ssh_userauth2", "Authenticated to host.")
            ),
            255,
            "unexpected_authentication",
        ),
    ],
)
def test_incomplete_or_unexpected_trace_does_not_prove_e2(
    change: Callable[[str], str], native: int, reason: str
) -> None:
    snapshot = Path("/tmp/qssh-pin-example/known_hosts")
    outcome = negotiation._interpret(
        change(_trace(snapshot)), "", native, _request(), snapshot, _ENDPOINT
    )
    assert outcome.exit_code == 9 and outcome.limitation == reason


def test_remote_text_on_stderr_is_not_evidence(pinfile: Path) -> None:
    runner = ReplayRunner(ProcessResult("", _trace(pinfile), 255))
    provider = negotiation.OpenSSHNegotiation(runner, pinfile)
    report = negotiate(provider, _request(), catalog.load_catalog(), authorized=True)
    assert report.evidence_level is None
    assert report.negotiated_kex is None and report.attempts[0].selected_kex is None


def test_remote_text_on_stderr_cannot_trigger_a_retry(pinfile: Path) -> None:
    runner = ReplayRunner(ProcessResult("", _REFUSED, 255))
    provider = negotiation.OpenSSHNegotiation(runner, pinfile)
    report = negotiate(provider, _request(3), catalog.load_catalog(), authorized=True)
    assert len(report.attempts) == 1
    assert report.exit_code == 9 and report.evidence_level is None


@pytest.mark.parametrize(
    ("diagnostic", "code", "reason"),
    [
        ("Host key verification failed.", 7, "host_identity_rejected"),
        (
            "Unable to negotiate: no matching key exchange method found.",
            8,
            "incompatible_algorithm",
        ),
        ("Bad SSH2 KexAlgorithms", 8, "incompatible_algorithm"),
    ],
)
def test_negative_openssh_evidence(
    pinfile: Path, diagnostic: str, code: int, reason: str
) -> None:
    runner = ReplayRunner(ProcessResult(diagnostic, "", 255))
    provider = negotiation.OpenSSHNegotiation(runner, pinfile)
    report = negotiate(provider, _request(3), catalog.load_catalog(), authorized=True)
    assert len(report.attempts) == 1
    assert report.evidence_level is None and report.exit_code == code
    assert report.attempts[0].limitation == reason


def test_bounded_retries_use_same_snapshot(pinfile: Path) -> None:
    runner = ReplayRunner(ProcessResult(_REFUSED, "", 255))
    provider = negotiation.OpenSSHNegotiation(runner, pinfile)
    report = negotiate(provider, _request(2), catalog.load_catalog(), authorized=True)
    assert [attempt.exit_code for attempt in report.attempts] == [5, 0]
    assert runner.snapshots[0] == runner.snapshots[1]


@pytest.mark.parametrize(("reason", "code"), [("timeout", 5), ("output_limit", 9)])
def test_runner_limits(pinfile: Path, reason: str, code: int) -> None:
    runner = ReplayRunner(ProcessFailure(reason))
    provider = negotiation.OpenSSHNegotiation(runner, pinfile)
    report = negotiate(provider, _request(3), catalog.load_catalog(), authorized=True)
    assert len(report.attempts) == 1 and report.exit_code == code
    assert report.evidence_level is None and report.attempts[0].limitation == reason


@pytest.mark.parametrize(
    ("contents", "reason", "code"),
    [
        ("# no pin\n", "missing_host_pin", 7),
        ("* ssh-ed25519 AAAA\n", "unsupported_known_hosts_record", 2),
        ("@revoked " + _PIN, "unsupported_known_hosts_record", 2),
        (f"{_ENDPOINT} ssh-ed25519 =bad=\n", "invalid_known_hosts_record", 2),
        ("x" * 65537, "known_hosts_limit", 2),
    ],
)
def test_pin_validation_rejects_before_process(
    pinfile: Path, contents: str, reason: str, code: int
) -> None:
    pinfile.write_text(contents)
    runner = ReplayRunner()
    result = negotiation.OpenSSHNegotiation(runner, pinfile).probe(_request())
    assert not runner.arguments
    assert result[0].limitation == reason and result[0].exit_code == code


def test_symlink_and_writable_pin_files_rejected(pinfile: Path) -> None:
    link = pinfile.with_name("link")
    link.symlink_to(pinfile)
    runner = ReplayRunner()
    assert (
        negotiation.OpenSSHNegotiation(runner, link).probe(_request())[0].limitation
        == "unreadable_known_hosts_file"
    )
    pinfile.chmod(0o666)
    assert (
        negotiation.OpenSSHNegotiation(runner, pinfile).probe(_request())[0].limitation
        == "untrusted_known_hosts_file"
    )
    assert not runner.arguments


def test_no_authorization_and_no_executable(
    pinfile: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(negotiation, "_trusted_status", lambda _: "missing")
    runner = ReplayRunner()
    provider = negotiation.OpenSSHNegotiation(runner, pinfile)
    with pytest.raises(ValueError, match="authorization"):
        negotiate(provider, _request(), catalog.load_catalog(), authorized=False)
    assert provider.probe(_request())[0].exit_code == 4 and not runner.arguments


@pytest.mark.parametrize("kex", ["+curve25519-sha256", "curve25519-sha256,other", "*"])
def test_no_kex_fallback_lists(kex: str) -> None:
    with pytest.raises(ValueError, match="one exact KEX"):
        NegotiationRequest(_request().target, kex, "ssh-ed25519")


def test_catalog_failure_and_text_output(
    pinfile: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    runner = ReplayRunner(ProcessResult(_REFUSED, "", 255))
    monkeypatch.setattr(app, "BoundedProcessRunner", lambda **_: runner)
    args = [
        "negotiate",
        _HOST,
        "--authorized",
        "--port",
        "2222",
        "--kex",
        _KEX,
        "--known-hosts",
        str(pinfile),
    ]
    assert app.main(args) == 5
    assert "connection_refused" in capsys.readouterr().out

    def invalid_catalog() -> None:
        raise catalog.CatalogError("invalid_catalog_json")

    monkeypatch.setattr(app, "load_catalog", invalid_catalog)
    assert app.main(args) == 2
    assert "invalid_catalog_json" in capsys.readouterr().out
    assert len(runner.arguments) == 1


def test_runner_preserves_nonzero_status_and_separate_streams() -> None:
    import sys

    result = BoundedProcessRunner().run_with_status(
        Path(sys.executable),
        (
            "-c",
            "import sys; print('trace'); "
            "print('banner', file=sys.stderr); sys.exit(255)",
        ),
    )
    assert result == ProcessResult("trace\n", "banner\n", 255)
