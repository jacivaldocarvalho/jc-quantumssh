# JC QuantumSSH

[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB)](pyproject.toml)
[![MIT License](https://img.shields.io/badge/License-MIT-blue)](LICENSE)
[![GitHub Actions Quality CI](https://github.com/jacivaldocarvalho/jc-quantumssh/actions/workflows/quality.yml/badge.svg?branch=main)](https://github.com/jacivaldocarvalho/jc-quantumssh/actions/workflows/quality.yml)
[![OpenSSH](https://img.shields.io/badge/SSH%20engine-OpenSSH-333333)](https://www.openssh.org/)
[![Linux](https://img.shields.io/badge/Platform-Linux-FCC624)](docs/development/setup.md)
[![Development stage](https://img.shields.io/badge/Stage-In%20development-orange)](docs/roadmap/roadmap.md)

JC QuantumSSH is a Python CLI for collecting SSH cryptographic evidence. A local client can support an algorithm that a server never advertises. A server can advertise an algorithm without completing an exchange with it. `qssh` makes these observations explicit and provides terminal and JSON output for review or automation.

## Why this matters

IT and telecommunications teams rely on SSH to administer servers, network equipment, and operational infrastructure. During a cryptographic migration, available algorithms differ across client versions, device platforms, and server configurations. An inventory of advertised algorithms helps identify candidates for testing. A controlled exchange adds evidence that a specific endpoint can use the required algorithm with a verified host identity.

SSH traffic captured today can face future disclosure if a sufficiently capable quantum computer can defeat the key agreement used to protect it. OpenSSH offers hybrid key exchange to address this long-term confidentiality risk. Host identity and user authentication have separate migration requirements. [OpenSSH post-quantum guidance](https://www.openssh.org/pq.html)

The project supports cryptographic agility by recording observed algorithms and their evidence sources, giving operators a consistent basis for checking compatibility before and after planned changes. The current CLI collects evidence from one authorized endpoint at a time. The roadmap describes planned readiness assessment and policy capabilities. [Project roadmap](docs/roadmap/roadmap.md)

## What works today

| Command | Evidence collected |
| --- | --- |
| [`qssh doctor`](docs/reference/doctor.md) | Local OpenSSH installation, capabilities, and effective configuration |
| [`qssh algorithms`](docs/reference/algorithms.md) | Local algorithm inventory classified against a versioned catalog |
| [`qssh discover`](docs/reference/discover.md) | Public SSH identification and initial server proposals (E1) |
| [`qssh negotiate`](docs/reference/negotiate.md) | One controlled key exchange with strict host-key verification (E2) |
| [`qssh audit`](docs/reference/audit.md) | Consolidated local inventory and E1, with optional independent E2 |

## Architecture and security

The [runtime architecture](docs/architecture/f04-runtime.md) separates CLI orchestration, evidence collection, and infrastructure adapters. The Python 3.12+ package has no third-party runtime dependencies. It uses a bounded TCP reader for the initial public advertisement and delegates cryptographic negotiation to OpenSSH. The toolchain uses uv, Hatchling, GNU Make, and GitHub Actions. Docker Compose provides the isolated test laboratory.

Remote commands require explicit authorization for a single numeric endpoint. E1 comes from an unauthenticated advertisement. E2 runs on a separate transport and requires an exact KEX, a pre-verified host pin, and both `NEWKEYS` markers. The probe disables credential-based authentication, forwarding, and multiplexing, and opens no remote command channel. See the [negotiation trust-file requirements](docs/reference/negotiate.md#trust-and-transport).

## Install and try

From a checkout, use Python 3.12 or later, uv, GNU Make, and OpenSSH.

```sh
make sync
uv run qssh doctor --format json
uv run qssh algorithms --format json
```

![Terminal recording of local OpenSSH diagnostics and the classified algorithm inventory](docs/assets/demos/doctor-algorithms.gif)

Replace the documentation address with an authorized numeric endpoint. For E2, supply a local file containing its independently verified host key.

```sh
uv run qssh discover 192.0.2.10 --authorized --port 2222 --format json
uv run qssh audit 192.0.2.10 --authorized --port 2222 --negotiate \
  --known-hosts ./trusted-hosts --kex mlkem768x25519-sha256 --format json
```

![Terminal recording of E1 discovery from a public SSH algorithm advertisement](docs/assets/demos/discover.gif)

![Terminal recording of an audit that reports public E1 and a separate verified E2 exchange](docs/assets/demos/audit-e1-e2.gif)

## Tests and observed results

```sh
make sync
make check
make install-check
```

The gates run Ruff, Mypy, pytest with coverage, Bandit, pip-audit, and a clean wheel installation. See the [development guide](docs/development/setup.md) for prerequisites and commands.

The [isolated laboratory](labs/README.md) recorded E1 and E2 for classical X25519, hybrid NTRU, and hybrid ML-KEM profiles. Mismatched host pins and incompatible KEX requirements stopped E2 while the audit retained earlier E1 evidence. See the [F04 acceptance record](docs/foundation/f04-acceptance.md) and [audit observations](labs/f04.5-evidence.md) for the tested scope and limitations.

## Project records

- [Documentation index](docs/README.md)
- [Foundation technical acceptance](docs/foundation/acceptance.md)
- [Laboratory and validation diagrams](docs/foundation/diagrams.md)
- [Roadmap](docs/roadmap/roadmap.md) and [traceability](docs/roadmap/traceability.md)
- [Changelog](CHANGELOG.md)

## License

Distributed under the MIT License. See [LICENSE](LICENSE) for more information.

## Author

**Jacivaldo Carvalho**

Telecommunications Engineer | DevOps Engineer | SRE | Networking

[GitHub](https://github.com/jacivaldocarvalho) | [LinkedIn](https://www.linkedin.com/in/jacivaldocarvalho) | [Website](https://www.jacivaldocarvalho.com/)
