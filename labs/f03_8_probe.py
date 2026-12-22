"""Measure complete SSH invocations in the existing F03.4 lab."""

import argparse
import json
import os
import platform
import re
import subprocess
import time
from datetime import UTC, datetime
from pathlib import Path
from statistics import median
from typing import TypedDict

PROFILES = {
    "classical": "curve25519-sha256",
    "hybrid-ntru": "sntrup761x25519-sha512",
    "hybrid-mlkem": "mlkem768x25519-sha256",
}
REPETITIONS = 5
SSH_OPTIONS = [
    "ssh",
    "-vv",
    "-F",
    "/opt/lab/ssh_config",
    "-T",
    "-o",
    "ControlMaster=no",
    "-o",
    "ControlPath=none",
    "-o",
    "ControlPersist=no",
    "-o",
    "ConnectTimeout=5",
    "-o",
    "HostKeyAlgorithms=ssh-ed25519",
    "-o",
    "PubkeyAcceptedAlgorithms=ssh-ed25519",
    "-o",
    "StrictHostKeyChecking=yes",
    "-o",
    "IdentityAgent=none",
]


class Sample(TypedDict):
    profile: str
    phase: str
    repetition: int
    elapsed_ns: int
    negotiated_kex: str
    exit_code: int
    host_verified: bool
    newkeys_sent_and_received: bool
    publickey_authenticated: bool


def query(*args: str) -> str:
    result = subprocess.run(
        args, capture_output=True, text=True, timeout=20, check=True
    )
    return (result.stdout or result.stderr).strip()


def inspect_lab(compose: list[str], project: str) -> str:
    network = json.loads(query("docker", "network", "inspect", f"{project}_lab"))[0]
    if (
        not network["Internal"]
        or network["EnableIPv6"]
        or network["Options"]["com.docker.network.bridge.gateway_mode_ipv4"]
        != "isolated"
        or len(network["Containers"]) != 4
    ):
        raise RuntimeError("The expected isolated lab network is unavailable.")

    images: set[str] = set()
    for service in ("client", *PROFILES):
        container = query(*compose, "ps", "-q", service)
        state = json.loads(query("docker", "inspect", container))[0]
        host = state["HostConfig"]
        if (
            host["Privileged"]
            or host["PortBindings"]
            or list(state["NetworkSettings"]["Networks"]) != [network["Name"]]
            or state["State"]["Health"]["Status"] != "healthy"
        ):
            raise RuntimeError(
                f"Lab isolation or readiness check failed for {service}."
            )
        images.add(state["Image"])
    if len(images) != 1:
        raise RuntimeError("Lab services do not share the same image.")
    return images.pop()


def measure(client: list[str], profile: str, phase: str, repetition: int) -> Sample:
    required_kex = PROFILES[profile]
    command = [
        *client,
        *SSH_OPTIONS,
        "-o",
        f"KexAlgorithms={required_kex}",
        profile,
        "true",
    ]
    start_ns = time.monotonic_ns()
    result = subprocess.run(
        command, capture_output=True, text=True, timeout=20, check=False
    )
    elapsed_ns = time.monotonic_ns() - start_ns

    # Keep only the expected diagnostic markers. Raw SSH traces can contain identities.
    trace = result.stderr
    negotiated = re.findall(r"^debug1: kex: algorithm: (\S+)$", trace, re.MULTILINE)
    host_verified = (
        f"Host '[{profile}]:2222' is known and matches the ED25519 host key." in trace
        and "Found key in /keys/known_hosts:" in trace
        and "kex: host key algorithm: ssh-ed25519" in trace
    )
    newkeys = "SSH2_MSG_NEWKEYS sent" in trace and "SSH2_MSG_NEWKEYS received" in trace
    authenticated = bool(
        re.search(r'^Authenticated to .* using "publickey"\.$', trace, re.M)
    )
    if not (
        result.returncode == 0
        and "Exit status 0" in trace
        and negotiated == [required_kex]
        and host_verified
        and newkeys
        and authenticated
    ):
        raise RuntimeError(
            f"{profile} {phase} {repetition}: required SSH evidence missing "
            f"(client exit {result.returncode})."
        )
    return {
        "profile": profile,
        "phase": phase,
        "repetition": repetition,
        "elapsed_ns": elapsed_ns,
        "negotiated_kex": negotiated[0],
        "exit_code": result.returncode,
        "host_verified": host_verified,
        "newkeys_sent_and_received": newkeys,
        "publickey_authenticated": authenticated,
    }


def collect(project: str) -> dict[str, object]:
    compose_file = Path(__file__).with_name("compose.yaml")
    compose = ["docker", "compose", "-f", str(compose_file), "-p", project]
    client = [*compose, "exec", "-T", "client"]
    started = datetime.now(UTC).isoformat()
    metadata = {
        "started_utc": started,
        "clock": "time.monotonic_ns on the host",
        "clock_resolution_seconds": time.get_clock_info("monotonic").resolution,
        "measurement_boundary": (
            "Host-side Compose exec invocation through SSH exit and output capture"
        ),
        "host_os": platform.system(),
        "host_kernel": platform.release(),
        "architecture": platform.machine(),
        "host_cpu_model": cpu_model(),
        "host_logical_cpus": os.cpu_count(),
        "python_version": platform.python_version(),
        "docker_engine": query("docker", "version", "--format", "{{.Server.Version}}"),
        "docker_compose": query("docker", "compose", "version", "--short"),
        "image_id": inspect_lab(compose, project),
        "openssh_client": query(*client, "ssh", "-V"),
        "openssh_server": query(
            *compose, "exec", "-T", "classical", "/usr/sbin/sshd", "-V"
        ),
        "debian_packages": query(
            *client, "dpkg-query", "-W", "openssh-client", "openssh-server"
        ).splitlines(),
        "network": "Internal isolated Compose bridge; no network emulation",
        "concurrency": 1,
        "warmups_per_profile": 1,
        "measured_repetitions_per_profile": REPETITIONS,
        "ssh_options": SSH_OPTIONS,
        "remote_command": "true (existing forced success command)",
        "required_kex": PROFILES,
    }
    profiles = list(PROFILES)
    samples = [measure(client, profile, "warmup", 1) for profile in profiles]
    measured: dict[str, list[int]] = {profile: [] for profile in profiles}
    for i in range(REPETITIONS):
        shift = i % len(profiles)
        for profile in profiles[shift:] + profiles[:shift]:
            sample = measure(client, profile, "measured", i + 1)
            samples.append(sample)
            measured[profile].append(sample["elapsed_ns"])
    summary = {
        profile: {
            "count": len(values),
            "min_ns": min(values),
            "median_ns": median(values),
            "max_ns": max(values),
        }
        for profile, values in measured.items()
    }
    return {
        "metadata": metadata,
        "samples_in_execution_order": samples,
        "measured_summary": summary,
    }


def cpu_model() -> str | None:
    cpuinfo = Path("/proc/cpuinfo")
    if cpuinfo.is_file():
        for line in cpuinfo.read_text().splitlines():
            name, _, value = line.partition(":")
            if name.strip() == "model name":
                return value.strip()
    return None


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--project", required=True, help="Running Compose lab project name"
    )
    args = parser.parse_args()
    try:
        report = collect(args.project)
    except (subprocess.SubprocessError, RuntimeError, KeyError, IndexError) as error:
        # Subprocess exception strings may include command output or local paths.
        message = (
            str(error) if isinstance(error, RuntimeError) else type(error).__name__
        )
        parser.exit(1, f"F03.8 probe failed: {message}\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
