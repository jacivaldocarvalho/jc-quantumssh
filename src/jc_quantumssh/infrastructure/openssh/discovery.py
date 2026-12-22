"""Controlled local OpenSSH discovery adapter."""

import re
import stat
from pathlib import Path

from jc_quantumssh.application.environment import Limitation, LocalCapabilities
from jc_quantumssh.application.ports.process import ProcessFailure, ProcessRunner

SSH_BINARY = Path("/usr/bin/ssh")
_VERSION = re.compile(r"^OpenSSH_(\d+\.\d+(?:p\d+)?)(?=[, \t]|$)", re.MULTILINE)
_ALGORITHM = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+@-]{0,127}")
_QUERIES = ("kex", "key", "sig", "cipher", "mac")
_CONFIG_OPTIONS = {
    "BatchMode": "yes",
    "CanonicalizeHostname": "no",
    "ClearAllForwardings": "yes",
    "ControlMaster": "no",
    "ControlPath": "none",
    "ControlPersist": "no",
    "ForwardAgent": "no",
    "ForwardX11": "no",
    "IdentityAgent": "none",
    "PermitLocalCommand": "no",
    "ProxyCommand": "none",
    "ProxyJump": "none",
    "StrictHostKeyChecking": "yes",
}
_CONFIG_ARGS = tuple(
    token
    for key, value in _CONFIG_OPTIONS.items()
    for token in ("-o", f"{key}={value}")
)
_CONFIG_LISTS = (
    "kexalgorithms",
    "hostkeyalgorithms",
    "pubkeyacceptedalgorithms",
    "ciphers",
    "macs",
)


def _trusted_status(path: Path) -> str:
    try:
        binary = path.lstat()
        if not stat.S_ISREG(binary.st_mode) or not binary.st_mode & stat.S_IXOTH:
            return "untrusted"
        parents = [parent.lstat() for parent in path.parents]
        if any(not stat.S_ISDIR(parent.st_mode) for parent in parents):
            return "untrusted"
        for entry in (binary, *parents):
            if entry.st_uid != 0 or entry.st_mode & (stat.S_IWGRP | stat.S_IWOTH):
                return "untrusted"
    except FileNotFoundError:
        return "missing"
    except OSError:
        return "unverified"
    return "available"


class OpenSSHDiscovery:
    def __init__(self, runner: ProcessRunner) -> None:
        self.runner = runner
        self.binary = SSH_BINARY

    def discover_local_capabilities(self) -> LocalCapabilities:
        status = _trusted_status(self.binary)
        if status != "available":
            return LocalCapabilities(
                status, limitations=(Limitation("openssh", f"executable_{status}"),)
            )
        executable = str(self.binary)
        try:
            version = self._version()
        except ProcessFailure as error:
            return LocalCapabilities(
                "unverified",
                executable,
                limitations=(Limitation("version", str(error)),),
            )
        limitations = []
        algorithms = {}
        for query in _QUERIES:
            try:
                output = self.runner.run(self.binary, ("-F", "none", "-Q", query))
                algorithms[query] = _algorithm_list(output.stdout.splitlines())
            except ProcessFailure as error:
                limitations.append(Limitation(query, str(error)))
        config: dict[str, str] = {}
        try:
            config = self._effective_config()
        except ProcessFailure as error:
            limitations.append(Limitation("effective_config", str(error)))
        return LocalCapabilities(
            "available", executable, version, algorithms, config, tuple(limitations)
        )

    def _version(self) -> str:
        result = self.runner.run(self.binary, ("-F", "none", "-V"))
        versions = list(_VERSION.finditer(f"{result.stderr}\n{result.stdout}"))
        if len(versions) != 1:
            raise ProcessFailure("unexpected_version")
        return versions[0].group(1)

    def _effective_config(self) -> dict[str, str]:
        result = self.runner.run(
            self.binary,
            (
                "-F",
                "none",
                "-G",
                "-T",
                "-l",
                "qssh-doctor",
                *_CONFIG_ARGS,
                "doctor.invalid",
            ),
        )
        # Avoid exporting paths, identities, proxy commands, or arbitrary output.
        fields: dict[str, str] = {}
        allowed = {key.lower(): value for key, value in _CONFIG_OPTIONS.items()}
        for line in result.stdout.splitlines():
            key, _, value = line.partition(" ")
            if key in allowed or key in _CONFIG_LISTS:
                if key in fields:
                    raise ProcessFailure("unexpected_config")
                fields[key] = value
        for key, expected in allowed.items():
            observed = fields.get(key)
            if observed is None and expected == "none" and key != "identityagent":
                # OpenSSH omits unset optional directives from its effective dump.
                continue
            if observed not in {
                expected,
                {"yes": "true", "no": "false"}.get(expected, expected),
            }:
                raise ProcessFailure("unexpected_config")
        for key in _CONFIG_LISTS:
            fields[key] = ",".join(_algorithm_list(fields.get(key, "").split(",")))
        fields.pop("proxycommand", None)
        fields.pop("proxyjump", None)
        return fields


def _algorithm_list(values: list[str]) -> list[str]:
    if not values or not all(_ALGORITHM.fullmatch(value) for value in values):
        raise ProcessFailure("invalid_algorithm_list")
    return list(dict.fromkeys(values))
