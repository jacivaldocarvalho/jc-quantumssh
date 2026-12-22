import json
import platform
import stat
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from jc_quantumssh.application.ports.process import ProcessFailure, ProcessResult
from jc_quantumssh.cli import app
from jc_quantumssh.infrastructure.openssh import discovery
from jc_quantumssh.infrastructure.processes.runner import BoundedProcessRunner

ALGORITHM = "ssh-ed25519"


def sample_configuration() -> str:
    options = {key.lower(): value for key, value in discovery._CONFIG_OPTIONS.items()}
    for key in discovery._CONFIG_LISTS:
        options[key] = ALGORITHM
    del options["controlpath"]
    options["canonicalizehostname"] = "false"
    options["stricthostkeychecking"] = "true"
    options["identityfile"] = "/private/sensitive-path"
    return "\n".join(f"{key} {value}" for key, value in options.items())


class FakeRunner:
    def __init__(self) -> None:
        self.calls: list[tuple[str, ...]] = []
        self.replies: dict[str, ProcessResult | ProcessFailure] = {
            "-V": ProcessResult("", "OpenSSH_9.6p1 distro metadata\n"),
            "-G": ProcessResult(sample_configuration(), ""),
        }

    def run(self, executable: Path, arguments: tuple[str, ...]) -> ProcessResult:
        assert executable == Path("/usr/bin/ssh")
        assert arguments[:2] == ("-F", "none")
        self.calls.append(arguments)
        operation = arguments[3] if arguments[2] == "-Q" else arguments[2]
        result = self.replies.get(operation, ProcessResult(f"{ALGORITHM}\n", ""))
        if isinstance(result, ProcessFailure):
            raise result
        return result


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch) -> FakeRunner:
    runner = FakeRunner()
    monkeypatch.setattr(app, "BoundedProcessRunner", lambda: runner)
    monkeypatch.setattr(discovery, "_trusted_status", lambda _path: "available")
    monkeypatch.setattr(platform, "system", lambda: "Linux")
    monkeypatch.setattr(platform, "machine", lambda: "x86_64")
    return runner


@pytest.mark.parametrize("output_format", ["json", "text"])
def test_doctor_success(
    client: FakeRunner, capsys: pytest.CaptureFixture[str], output_format: str
) -> None:
    assert app.main(["doctor", "--format", output_format]) == 0
    output = capsys.readouterr().out
    assert "sensitive-path" not in output and "distro metadata" not in output
    assert len(client.calls) == 7
    assert client.calls[-1][2:6] == ("-G", "-T", "-l", "qssh-doctor")
    assert client.calls[-1][-1] == "doctor.invalid"
    assert "CanonicalizeHostname=no" in client.calls[-1]
    if output_format == "json":
        result = json.loads(output)
        assert result["schema_version"] == "1.0"
        assert result["exit_code"] == 0
        assert (result["os"], result["architecture"]) == ("Linux", "x86_64")
        assert result["openssh"]["version"] == "9.6p1"
        assert result["openssh"]["algorithms"]["key"] == [ALGORITHM]
        assert result["openssh"]["effective_config"]["stricthostkeychecking"] == "true"
    else:
        assert "OpenSSH dependency: available" in output
        assert "Effective managed SSH configuration:" in output


@pytest.mark.parametrize("status", ["missing", "untrusted", "unverified"])
def test_unavailable_dependencies(
    client: FakeRunner,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    status: str,
) -> None:
    monkeypatch.setattr(discovery, "_trusted_status", lambda _path: status)
    assert app.main(["doctor", "--format", "json"]) == 4
    output = json.loads(capsys.readouterr().out)
    assert output["openssh"]["limitations"] == [
        {"check": "openssh", "reason": f"executable_{status}"}
    ]
    assert not client.calls


def test_unsupported_platform(
    client: FakeRunner,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(platform, "system", lambda: "Darwin")
    assert app.main(["doctor", "--format", "json"]) == 9
    assert json.loads(capsys.readouterr().out)["openssh"]["status"] == "not_checked"
    assert not client.calls


def test_arm64_supported(client: FakeRunner, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(platform, "machine", lambda: "aarch64")
    assert app.main(["doctor"]) == 0
    assert client.calls


@pytest.mark.parametrize(
    "version_reply",
    [
        ProcessResult("unexpected binary", ""),
        ProcessResult("", "OpenSSH_9.6p1\nOpenSSH_10.0p2\n"),
        ProcessFailure("timeout"),
    ],
)
def test_bad_version(
    client: FakeRunner, version_reply: ProcessResult | ProcessFailure
) -> None:
    client.replies["-V"] = version_reply
    assert app.main(["doctor"]) == 4
    assert len(client.calls) == 1


@pytest.mark.parametrize(
    "config",
    [
        "unexpected data",
        sample_configuration() + "\nbatchmode no",
        sample_configuration().replace("forwardagent no", "forwardagent yes"),
        sample_configuration().replace("ciphers ssh-ed25519", "ciphers bad token"),
    ],
)
def test_partial_diagnostics(
    client: FakeRunner, capsys: pytest.CaptureFixture[str], config: str
) -> None:
    client.replies["kex"] = ProcessFailure("timeout")
    client.replies["mac"] = ProcessResult("\x1b[31m SECRET", "")
    client.replies["-G"] = ProcessResult(config, "")
    assert app.main(["doctor", "--format", "json"]) == 9
    raw = capsys.readouterr().out
    assert "SECRET" not in raw
    result = json.loads(raw)["openssh"]
    assert result["version"] == "9.6p1"
    assert set(result["algorithms"]) == {"cipher", "key", "sig"}
    assert result["effective_config"] == {}
    assert [issue["check"] for issue in result["limitations"]] == [
        "kex",
        "mac",
        "effective_config",
    ]


@pytest.mark.parametrize(
    "arguments", [[], ["doctor", "--format", "yaml"], ["doctor", "host"]]
)
def test_invalid_arguments(arguments: list[str]) -> None:
    with pytest.raises(SystemExit) as error:
        app.main(arguments)
    assert error.value.code == 2


@pytest.mark.parametrize(
    ("mode", "owner", "expected"),
    [
        (stat.S_IFREG | 0o755, 0, "available"),
        (stat.S_IFREG | 0o755, 1000, "untrusted"),
        (stat.S_IFREG | 0o775, 0, "untrusted"),
        (stat.S_IFREG | 0o644, 0, "untrusted"),
        (stat.S_IFLNK | 0o777, 0, "untrusted"),
    ],
)
def test_trusted_path(
    monkeypatch: pytest.MonkeyPatch, mode: int, owner: int, expected: str
) -> None:
    def fixture_stat(path: Path) -> SimpleNamespace:
        if path.name == "ssh":
            return SimpleNamespace(st_mode=mode, st_uid=owner)
        return SimpleNamespace(st_mode=stat.S_IFDIR | 0o755, st_uid=0)

    monkeypatch.setattr(Path, "lstat", fixture_stat)
    assert discovery._trusted_status(Path("/usr/bin/ssh")) == expected


def test_missing_executable(tmp_path: Path) -> None:
    assert discovery._trusted_status(tmp_path / "ssh") == "missing"


def test_process_output_and_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("SSH_AUTH_SOCK", "secret")
    code = (
        "import os, sys; print(os.getcwd()); "
        "print(os.getenv('SSH_AUTH_SOCK')); print('diagnostic', file=sys.stderr)"
    )
    result = BoundedProcessRunner().run(Path(sys.executable), ("-c", code))
    assert result == ProcessResult("/\nNone\n", "diagnostic\n")


@pytest.mark.parametrize(
    ("code", "reason"),
    [
        ("raise SystemExit(12)", "nonzero_exit"),
        ("import time; time.sleep(10)", "timeout"),
        ("import os, time; os.close(1); os.close(2); time.sleep(10)", "timeout"),
        (
            "import sys; print('a' * 1000); print('a' * 1000, file=sys.stderr)",
            "output_limit",
        ),
        ("import os; os.write(1, bytes([255]))", "invalid_output"),
    ],
)
def test_process_failure(code: str, reason: str) -> None:
    runner = BoundedProcessRunner(timeout=0.5, output_limit=1500)
    with pytest.raises(ProcessFailure, match=f"^{reason}$"):
        runner.run(Path(sys.executable), ("-c", code))


def test_process_launch_failure(tmp_path: Path) -> None:
    with pytest.raises(ProcessFailure, match="^process_error$"):
        BoundedProcessRunner().run(tmp_path / "ssh", ())
