"""Managed OpenSSH probe with an explicit host pin and no credential methods."""

import os
import re
import stat
from math import ceil
from pathlib import Path
from tempfile import TemporaryDirectory

from jc_quantumssh.application.negotiation import NegotiationAttempt, NegotiationRequest
from jc_quantumssh.application.ports.process import (
    ObservedProcessRunner,
    ProcessFailure,
)
from jc_quantumssh.infrastructure.openssh.discovery import (
    _CONFIG_ARGS,
    SSH_BINARY,
    _trusted_status,
)

_USER = "qssh-probe"
_MAX_PINS = 64 * 1024
# TemporaryDirectory creates a private directory under this fixed parent.
_PIN_DIRECTORY = Path("/tmp")  # nosec B108
_LOG_SOURCES = (
    "kex.c:choose_kex",
    "kex.c:choose_hostkeyalg",
    "kex.c:kex_send_newkeys",
    "kex.c:kex_input_newkeys",
    "sshconnect.c:check_host_key",
    "sshconnect2.c:ssh_userauth2",
)
_LOG_OPTION = ",".join(f"{source}():*" for source in _LOG_SOURCES)
_TAG = re.compile(
    r"(?:debug[123]: )?([A-Za-z0-9_]+\.c:[A-Za-z0-9_]+)"
    r"\(\):[0-9]+ \(bin=(?:/usr/bin/)?ssh, pid=([0-9]+)\): (.*)"
)
_IDENTIFIER = r"[A-Za-z0-9][A-Za-z0-9._@+-]{0,63}"


class PinError(Exception):
    """The supplied trust file cannot provide an exact usable pin."""


def _endpoint(request: NegotiationRequest) -> str:
    target = request.target
    return target.address if target.port == 22 else f"[{target.address}]:{target.port}"


def _pins(path: Path, endpoint: str) -> bytes:
    flags = os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW
    try:
        with os.fdopen(os.open(path, flags), "rb") as source:
            info = os.fstat(source.fileno())
            if (
                not stat.S_ISREG(info.st_mode)
                or info.st_uid not in {0, os.geteuid()}
                or info.st_mode & (stat.S_IWGRP | stat.S_IWOTH)
            ):
                raise PinError("untrusted_known_hosts_file")
            data = source.read(_MAX_PINS + 1)
    except OSError as error:
        raise PinError("unreadable_known_hosts_file") from error
    if len(data) > _MAX_PINS:
        raise PinError("known_hosts_limit")
    expected = endpoint.encode("ascii")
    records = []
    for raw_line in data.splitlines():
        line = raw_line.strip()
        if not line or line.startswith(b"#"):
            continue
        fields = line.split(maxsplit=3)
        host = fields[0]
        if len(fields) < 3 or any(marker in host for marker in b"@|*?!,"):
            raise PinError("unsupported_known_hosts_record")
        if host == expected:
            key_type, key_blob = fields[1:3]
            if not re.fullmatch(rb"[A-Za-z0-9._@+-]+", key_type) or not re.fullmatch(
                rb"[A-Za-z0-9+/]+={0,2}", key_blob
            ):
                raise PinError("invalid_known_hosts_record")
            records.append(b" ".join((host, key_type, key_blob)) + b"\n")
    if not records:
        raise PinError("missing_host_pin")
    return b"".join(records)


class OpenSSHNegotiation:
    def __init__(self, runner: ObservedProcessRunner, known_hosts: Path) -> None:
        self.runner = runner
        self.known_hosts = known_hosts

    def probe(self, request: NegotiationRequest) -> tuple[NegotiationAttempt, ...]:
        status = _trusted_status(SSH_BINARY)
        if status != "available":
            return (NegotiationAttempt(4, f"executable_{status}"),)
        endpoint = _endpoint(request)
        try:
            pins = _pins(self.known_hosts, endpoint)
        except PinError as error:
            reason = str(error)
            return (
                NegotiationAttempt(7 if reason == "missing_host_pin" else 2, reason),
            )

        attempts = []
        try:
            with TemporaryDirectory(
                prefix="qssh-pin-", dir=_PIN_DIRECTORY
            ) as directory:
                snapshot = Path(directory) / "known_hosts"
                snapshot.write_bytes(pins)
                snapshot.chmod(0o600)
                for _ in range(request.target.attempts):
                    result = self._attempt(request, snapshot, endpoint)
                    attempts.append(result)
                    if result.limitation != "connection_refused":
                        break
        except OSError:
            attempts.append(NegotiationAttempt(1, "pin_snapshot_error"))
        return tuple(attempts)

    def _attempt(
        self, request: NegotiationRequest, snapshot: Path, endpoint: str
    ) -> NegotiationAttempt:
        options = {
            "KexAlgorithms": request.kex,
            "HostKeyAlgorithms": request.host_key_algorithm,
            "UserKnownHostsFile": str(snapshot),
            "GlobalKnownHostsFile": "none",
            "KnownHostsCommand": "none",
            "VerifyHostKeyDNS": "no",
            "UpdateHostKeys": "no",
            "PreferredAuthentications": "none",
            "PubkeyAuthentication": "no",
            "PasswordAuthentication": "no",
            "KbdInteractiveAuthentication": "no",
            "HostbasedAuthentication": "no",
            "GSSAPIAuthentication": "no",
            "NumberOfPasswordPrompts": "0",
            "IdentityFile": "none",
            "CertificateFile": "none",
            "Tunnel": "no",
            "ConnectionAttempts": "1",
            "ConnectTimeout": str(ceil(request.target.timeout)),
            "LogLevel": "ERROR",
            "LogVerbose": _LOG_OPTION,
        }
        args = (
            "-F",
            "none",
            "-N",
            "-T",
            "-n",
            "-E",
            "/proc/self/fd/1",
            "-l",
            _USER,
            "-p",
            str(request.target.port),
            *_CONFIG_ARGS,
            *(
                token
                for key, value in options.items()
                for token in ("-o", f"{key}={value}")
            ),
            "--",
            request.target.address,
        )
        try:
            result = self.runner.run_with_status(SSH_BINARY, args)
        except ProcessFailure as error:
            reason = str(error)
            return NegotiationAttempt(5 if reason == "timeout" else 9, reason)
        return _interpret(
            result.stdout, result.stderr, result.exit_code, request, snapshot, endpoint
        )


def _interpret(
    trace: str,
    stderr: str,
    native_exit: int,
    request: NegotiationRequest,
    snapshot: Path,
    endpoint: str,
) -> NegotiationAttempt:
    # User authentication banners are written to stderr by OpenSSH.
    # Only the dedicated, source-tagged debug stream can establish positive evidence.
    events: list[tuple[str, str]] = []
    pids = set()
    unexpected_lines = []
    for line in trace.split("\n"):
        line = line.removesuffix("\r")
        if not line:
            continue
        match = _TAG.fullmatch(line)
        if match and match[1] in _LOG_SOURCES:
            events.append((match[1], match[3]))
            pids.add(match[2])
        else:
            unexpected_lines.append(line)

    def one(source: str, pattern: str) -> tuple[int, str]:
        hits = [
            (index, event.group(0))
            for index, (tag, message) in enumerate(events)
            if tag == source and (event := re.fullmatch(pattern, message))
        ]
        return hits[0] if len(hits) == 1 and len(pids) == 1 else (-1, "")

    kex_i, kex = one("kex.c:choose_kex", rf"kex: algorithm: {_IDENTIFIER}")
    host_i, host = one(
        "kex.c:choose_hostkeyalg", rf"kex: host key algorithm: {_IDENTIFIER}"
    )
    match_i, _ = one(
        "sshconnect.c:check_host_key",
        rf"Host '{re.escape(endpoint)}' is known and matches the \S+ host key\.",
    )
    pin_i, _ = one(
        "sshconnect.c:check_host_key",
        rf"Found key in {re.escape(str(snapshot))}:[1-9][0-9]*",
    )
    sent_i, _ = one("kex.c:kex_send_newkeys", "SSH2_MSG_NEWKEYS sent")
    received_i, _ = one("kex.c:kex_input_newkeys", "SSH2_MSG_NEWKEYS received")
    selected_kex = kex.removeprefix("kex: algorithm: ") or None
    selected_host = host.removeprefix("kex: host key algorithm: ") or None
    verified_host = 0 <= kex_i < host_i < match_i < pin_i
    completed = verified_host and pin_i < sent_i < received_i
    accepted = any(
        source == "sshconnect2.c:ssh_userauth2"
        and message.startswith("Authenticated to ")
        for source, message in events
    )
    denial_pattern = (
        rf"{_USER}@{re.escape(request.target.address)}: Permission denied "
        r"\([a-zA-Z0-9,._@+-]*\)\."
    )
    denied = (
        native_exit == 255
        and len(unexpected_lines) == 1
        and bool(re.fullmatch(denial_pattern, unexpected_lines[0]))
        and trace.rstrip("\r\n").endswith(unexpected_lines[0])
    )
    expected = (
        selected_kex == request.kex and selected_host == request.host_key_algorithm
    )
    if expected and completed and denied and not accepted:
        exit_code, reason = 0, None
    elif any(
        event in events
        for event in (
            ("kex.c:choose_kex", "kex: algorithm: (no match)"),
            ("kex.c:choose_hostkeyalg", "kex: host key algorithm: (no match)"),
        )
    ):
        exit_code, reason = 8, "incompatible_algorithm"
    elif native_exit == 255 and trace.strip() == (
        f"ssh: connect to host {request.target.address} port {request.target.port}: "
        "Connection refused"
    ):
        exit_code, reason = 5, "connection_refused"
    else:
        exit_code, reason = _failure(trace, stderr, accepted or native_exit == 0)
    return NegotiationAttempt(
        exit_code,
        reason,
        native_exit,
        selected_kex,
        selected_host,
        sent_i >= 0,
        received_i >= 0,
        verified_host,
        "unexpected_success"
        if accepted or native_exit == 0
        else "denied"
        if denied
        else "unobserved",
    )


def _failure(trace: str, stderr: str, authenticated: bool) -> tuple[int, str]:
    if authenticated:
        return 9, "unexpected_authentication"
    output = f"{trace}\n{stderr}"
    if "Host key verification failed" in output:
        return 7, "host_identity_rejected"
    if any(
        marker in output
        for marker in (
            "no matching key exchange method",
            "no matching host key type",
            "Bad SSH2 KexAlgorithms",
            "Bad key types",
        )
    ):
        return 8, "incompatible_algorithm"
    return 9, "incomplete_exchange_evidence"
