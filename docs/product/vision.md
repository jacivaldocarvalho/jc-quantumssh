# 1. F00 — Product vision and scope

## 1.1 Identity and positioning

| Attribute | Approved definition |
|---|---|
| Product | JC QuantumSSH |
| Repository | `jc-quantumssh` |
| PyPI distribution | `jc-quantumssh` (availability to be verified) |
| CLI command | `qssh` |
| Category | Cybersecurity, network security and post-quantum cryptography (PQC) |
| Development language | Python |
| SSH engine | OpenSSH |
| License at F00 approval | Apache 2.0 |
| Development model | Open Source Core |
| Initial distribution | PyPI and GitHub |
| Initial operating platform | Linux |
| Audience | Infrastructure professionals and enterprises |
| Technical documentation | English |
| Planning, prompts and execution reports | Brazilian Portuguese |

F03.9.1 adopted the [MIT License](../../LICENSE) for the project. Third-party components retain their respective licenses.

### Vision

Develop a modular solution to assess, implement, monitor and manage the post-quantum security of SSH connections in computing and telecommunications infrastructure.

**Mission:** facilitate the transition from traditional environments to cryptographic mechanisms designed to resist quantum threats while preserving interoperability, security and operational continuity.

The product will focus on engineering, cryptographic governance and automation rather than replacing the SSH protocol or implementing cryptographic primitives.

## 1.2 Product ecosystem

The products share a reusable Python core to avoid duplicated logic.

```mermaid
flowchart TD
    P[JC QuantumSSH] --> CLI[CLI: Python / PyPI]
    P --> WEB[Platform: Web / API]
    P --> GW[Gateway: Secure Access]
    CLI --> CORE[Shared QuantumSSH Core]
    WEB --> CORE
    GW --> CORE
    CORE --> D[Cryptographic Discovery and OpenSSH Adapter]
    CORE --> A[Assessment, Risk and Policies]
    CORE --> B[Benchmark, Reporting and Audit]
```

| Product | Scope | Delivery order |
|---|---|---|
| JC QuantumSSH CLI | Python/PyPI package for auditing, diagnosis, compatibility assessment and secure access | First |
| JC QuantumSSH Platform | Centralized inventory, analytics, dashboard, and cryptographic governance | Second |
| JC QuantumSSH Gateway | Enterprise secure access, identity control, session management and auditing | Third |

Adopt a CLI-first approach: validate the core before creating the web interface.

## 1.3 Target audience and use cases

| Segment | Application |
|---|---|
| Internet service providers | Cryptographic audits of network devices |
| Telecommunications operators | Secure migration of critical infrastructure |
| Data centers | Remote access management |
| Cloud computing companies | Cryptographic governance |
| DevOps and SRE teams | Connection automation and validation |
| Security teams | Inventory and risk assessment |
| Universities | Post-quantum cryptography research |
| Equipment manufacturers | Interoperability testing |

## 1.4 MVP modules

| ID | Module | Priority |
|---|---|---|
| M01 | Environment Discovery | Essential |
| M02 | SSH Algorithm Discovery | Essential |
| M03 | Remote Host Assessment | Essential |
| M04 | PQC Readiness Assessment | Essential |
| M05 | Cryptographic Risk Engine | Essential |
| M06 | Cryptographic Policy Engine | Essential |
| M07 | Secure SSH Connection | Essential |
| M08 | Inventory Management | High |
| M09 | Reporting Engine | High |
| M10 | Performance Benchmark | High |
| M11 | Migration Advisor | High |
| M12 | Automation Integration | Evolutionary |

### Illustrative CLI usage (not implemented)

```bash
pip install jc-quantumssh
qssh doctor
qssh audit server.example.com
qssh scan --inventory hosts.yaml
qssh policy check --inventory hosts.yaml
qssh connect admin@server.example.com --require-pqc
qssh benchmark server.example.com
qssh report --format json
```

The package installation line describes the intended interface after distribution; the package is not claimed to be published.

### Illustrative audit output (synthetic)

```text
$ qssh audit server.example.com
Running cryptographic assessment...
Host reachable                 PASS
SSH protocol                   2.0
Hybrid PQC key exchange        SUPPORTED
ML-KEM-768                     SUPPORTED
PQC host authentication        NOT VERIFIED
PQC user authentication        NOT VERIFIED
Legacy algorithms offered      DETECTED

PQC READINESS SCORE: 75/100
Status: Partially quantum-ready
Recommendation: Validate authentication and review legacy algorithms.
```

This F00 output was illustrative, not a result computed from the later F01/F02 model. The final engine must use transparent, repeatable, versioned criteria.

## 1.5 Independent cryptographic security dimensions

| Dimension | Evaluation |
|---|---|
| Key Exchange | Establishment of shared keys |
| Host Authentication | Server authentication |
| User Authentication | User authentication |
| Symmetric Encryption | Data protection |
| Integrity Protection | Message integrity |
| Algorithm Negotiation | Cryptographic negotiation |
| Key Lifecycle | Key lifecycle |
| Crypto Agility | Ability to evolve cryptographic mechanisms |

Each dimension must be evaluated independently, with evidence and recommendations. ML-KEM support alone must not be interpreted as full post-quantum protection.

## 1.6 Conceptual architecture

The architecture is modular, inspired by Clean Architecture and Ports and Adapters, without unnecessary MVP complexity.

```mermaid
flowchart TD
    I[Interface: CLI / future REST API] --> A[Application: Use Cases and Orchestration]
    A --> D[Domain: Assessment, Risks, Policies]
    A --> P[Ports]
    X[Infrastructure: OpenSSH, Storage, Network] -. implements .-> P
    X --> SSH[OpenSSH]
    X --> LAB[PQC Lab]
    X --> H[Remote Hosts]
```

Security, testing and observability are cross-cutting concerns.

## 1.7 Initial technology stack

| Technology | Purpose |
|---|---|
| Python 3.12+ | Core development |
| OpenSSH | SSH communication engine |
| Typer | CLI interface |
| Rich | Terminal rendering |
| Pydantic | Modeling and validation |
| SQLite | Local persistence |
| PyYAML | Inventories and policies |
| Pytest | Automated tests |
| Ruff | Lint and formatting |
| Mypy | Static typing |
| Bandit | Security analysis |
| uv | Dependency management |
| Hatchling | Python packaging |
| Docker | Reproducible laboratory |
| Linux NetEm | Network condition emulation |
| GitHub Actions | CI/CD |
| PyPI | Distribution |
| MkDocs Material | Documentation |

FastAPI, React, PostgreSQL, Redis and Kubernetes are deferred until needed in later stages.

The initial repository concept included source, test, laboratory, example, article and documentation directories, GitHub workflows and governance files. The refined architecture in [Section 3.4](../architecture/overview.md#34-refined-python-module-structure) and the approved F03.1 governance supersede the preliminary tree. The [foundation record](../foundation/acceptance.md#local-governance) documents the current local scope.

## 1.8 Mandatory engineering principles

- Do not implement cryptographic primitives.
- Do not silently downgrade cryptographic mechanisms.
- Do not store passwords or private keys in logs.
- Do not disable server identity verification.
- Distinguish advertised, negotiated and effectively validated algorithms.
- Perform audits only in authorized environments.
- Ensure interoperability and crypto agility.
- Apply Secure by Design and Zero Trust principles.
- Do not claim compliance or security without evidence.
- Maintain traceability of architectural decisions.
- Use NIST and IETF standards and official OpenSSH documentation.
- Apply secure software supply-chain practices.

## 1.9 Initial success criteria

| Indicator | Target |
|---|---|
| PyPI publication | Installable package |
| Core unit test coverage | At least 90% |
| Unresolved known critical vulnerabilities | Zero before release |
| Silent downgrade in tested scenarios | Zero |
| Laboratory | Reproducible |
| Reports | JSON and terminal presentation |
| Compatibility | Linux initially |
| Documentation | English |
| CI/CD | Automated quality gates |
| Research | Experimentally reproducible results |

See the [roadmap](../roadmap/roadmap.md) for phase planning. The token-efficiency policy is part of the [local governance](../foundation/acceptance.md#local-governance). F00 was formally accepted without observations.
