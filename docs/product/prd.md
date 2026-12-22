# 2. F01 — Product requirements

## 2.1 PRD objectives and scope

PRD v1.0 was formally approved, including the 84 RFs and 25 RNFs.

- Identify the exposure of SSH infrastructures to quantum threats.
- Evaluate compatibility with post-quantum cryptographic mechanisms.
- Automate cryptographic audits in authorized environments.
- Establish connections with explicit cryptographic policies.
- Support migration of legacy devices.
- Produce auditable technical evidence.
- Experimentally assess the impact of PQC on networks.
- Provide a reusable core for future integrations.

| Included in MVP | Excluded from MVP |
|---|---|
| Python CLI | Web dashboard |
| Reusable library | Enterprise gateway |
| SSH auditing | Multi-tenancy |
| PQC assessment | Centralized authentication |
| Cryptographic policies | Session recording |
| Local inventory | Custom cryptographic implementation |
| Secure connection | Mobile application |
| Reports | Automatic remediation |
| Benchmark | HSM integration |
| Migration guidance | Managed SaaS service |

Out-of-scope functions are deferred, not necessarily discarded.

## 2.2 Personas

| Persona | Primary need |
|---|---|
| Network engineer | Identify PQC-incompatible equipment |
| Telecommunications engineer | Evaluate impacts on links and critical infrastructure |
| Security analyst | Audit cryptographic exposure |
| DevOps engineer | Integrate cryptographic policies into CI/CD |
| SRE | Monitor risks and connection reliability |
| Linux administrator | Establish SSH connections with explicit requirements |
| Infrastructure architect | Plan post-quantum migration |
| Researcher | Conduct reproducible experiments |

## 2.3 Functional requirements

Each requirement retains its original identifier and meaning. The phase shown in each module defines the approved implementation allocation.

### M01 — Environment Discovery (F04)

- **RF-001** — Detect the operating system and architecture.
- **RF-002** — Identify the OpenSSH installation and version.
- **RF-003** — Query algorithms available on the client.
- **RF-004** — Verify mandatory dependencies.
- **RF-005** — Identify the effective SSH configuration.
- **RF-006** — Diagnose environment limitations.
- **RF-007** — Export structured diagnostics.

### M02 — SSH Algorithm Discovery (F04)

- **RF-008** — Identify key exchange algorithms.
- **RF-009** — Identify host authentication algorithms.
- **RF-010** — Identify user authentication algorithms when observable.
- **RF-011** — Identify symmetric ciphers.
- **RF-012** — Identify integrity mechanisms.
- **RF-013** — Classify classical, hybrid and post-quantum algorithms.
- **RF-014** — Distinguish supported, advertised and negotiated algorithms.

### M03 — Remote Host Assessment (F04)

- **RF-015** — Verify SSH service availability.
- **RF-016** — Identify the advertised protocol version.
- **RF-017** — Collect the server's cryptographic proposals.
- **RF-018** — Conduct controlled negotiation tests.
- **RF-019** — Support custom SSH ports.
- **RF-020** — Apply time and attempt limits.
- **RF-021** — Record evidence and assessment limitations.

### M04 — PQC Readiness Assessment (F05)

- **RF-022** — Assess compatibility with hybrid key exchange.
- **RF-023** — Assess post-quantum server authentication.
- **RF-024** — Assess post-quantum user authentication.
- **RF-025** — Assess symmetric protection.
- **RF-026** — Assess each dimension independently.
- **RF-027** — Calculate readiness and coverage indicators.
- **RF-028** — Classify inconclusive results without presuming security.

### M05 — Cryptographic Risk Engine (F05)

- **RF-029** — Identify vulnerable or obsolete algorithms.
- **RF-030** — Identify potential exposure to Harvest Now, Decrypt Later (HNDL).
- **RF-031** — Classify risks by severity.
- **RF-032** — Consider asset criticality.
- **RF-033** — Produce traceable recommendations.
- **RF-034** — Version assessment rules.
- **RF-035** — Distinguish quantum risks from conventional cryptographic risks.

### M06 — Cryptographic Policy Engine (F06)

- **RF-036** — Load declarative YAML policies.
- **RF-037** — Validate policy schema and content.
- **RF-038** — Define permitted algorithms.
- **RF-039** — Define prohibited algorithms.
- **RF-040** — Require hybrid or post-quantum mechanisms.
- **RF-041** — Assess asset compliance.
- **RF-042** — Return deterministic results and exit codes.

### M07 — Secure SSH Connection (F06)

- **RF-043** — Establish connections using OpenSSH.
- **RF-044** — Require post-quantum key exchange when requested.
- **RF-045** — Apply explicit cryptographic policies.
- **RF-046** — Prevent unauthorized downgrade.
- **RF-047** — Preserve server identity verification.
- **RF-048** — Integrate native authentication and SSH Agent.
- **RF-049** — Preserve interactive terminal behavior.

### M08 — Inventory Management (F07)

- **RF-050** — Import YAML and JSON inventories.
- **RF-051** — Validate addresses, ports and metadata.
- **RF-052** — Organize assets into groups.
- **RF-053** — Associate criticality with assets.
- **RF-054** — Run concurrent audits with limits.
- **RF-055** — Persist results locally.
- **RF-056** — Query assessment history.

### M09 — Reporting Engine (F07)

- **RF-057** — Present results in the terminal.
- **RF-058** — Export JSON reports.
- **RF-059** — Export CSV reports.
- **RF-060** — Generate a consolidated inventory summary.
- **RF-061** — Present evidence and recommendations.
- **RF-062** — Identify the versions of rules used.
- **RF-063** — Remove sensitive information from reports.

### M10 — Performance Benchmark (F08)

- **RF-064** — Compare classical and hybrid algorithms.
- **RF-065** — Measure connection establishment time.
- **RF-066** — Run multiple controlled repetitions.
- **RF-067** — Calculate latency statistics.
- **RF-068** — Collect local CPU and memory metrics.
- **RF-069** — Record experimental conditions and parameters.
- **RF-070** — Export reproducible results.

### M11 — Migration Advisor (F08)

- **RF-071** — Identify cryptographic incompatibilities.
- **RF-072** — Recommend software upgrades when supported by evidence.
- **RF-073** — Prioritize critical assets.
- **RF-074** — Identify legacy dependencies.
- **RF-075** — Suggest transition policies.
- **RF-076** — Generate migration plans without automatically executing them.
- **RF-077** — Identify limitations and residual risks.

### M12 — Automation Integration (F09)

- **RF-078** — Provide a non-interactive interface.
- **RF-079** — Provide structured output for pipelines.
- **RF-080** — Standardize exit codes.
- **RF-081** — Enable use as a Python library.
- **RF-082** — Provide Ansible integration examples.
- **RF-083** — Provide CI/CD integration examples.
- **RF-084** — Version public contracts.

### Functional requirement distribution

| Phase | Modules | Requirements | Count |
|---|---|---|---:|
| F04 | M01–M03 | RF-001 through RF-021 | 21 |
| F05 | M04–M05 | RF-022 through RF-035 | 14 |
| F06 | M06–M07 | RF-036 through RF-049 | 14 |
| F07 | M08–M09 | RF-050 through RF-063 | 14 |
| F08 | M10–M11 | RF-064 through RF-077 | 14 |
| F09 | M12 | RF-078 through RF-084 | 7 |
| **Total** | **12 modules** | | **84** |

## 2.4 Non-functional requirements

| ID | Category | Requirement |
|---|---|---|
| RNF-001 | Security | Do not implement custom cryptographic primitives. |
| RNF-002 | Security | Prevent silent cryptographic downgrades. |
| RNF-003 | Security | Preserve host identity verification. |
| RNF-004 | Privacy | Do not persist credentials or private keys. |
| RNF-005 | Security | Prevent command injection. |
| RNF-006 | Reliability | Handle network failures without compromising execution. |
| RNF-007 | Performance | Control concurrency and resource consumption. |
| RNF-008 | Portability | Initially support Linux x86-64 and ARM64. |
| RNF-009 | Compatibility | Detect effective OpenSSH capabilities. |
| RNF-010 | Maintainability | Maintain modular architecture and low coupling. |
| RNF-011 | Testability | Achieve at least 90% coverage of the core. |
| RNF-012 | Usability | Provide a consistent, documented CLI. |
| RNF-013 | Observability | Provide configurable structured logs. |
| RNF-014 | Reproducibility | Version dependencies and environments. |
| RNF-015 | Interoperability | Use SSH, NIST and IETF standards. |
| RNF-016 | Auditability | Trace evidence, policies and versions. |
| RNF-017 | Extensibility | Allow new algorithms to be added. |
| RNF-018 | Integrity | Validate inputs and configurations. |
| RNF-019 | Distribution | Support installation using conventional Python tools. |
| RNF-020 | Documentation | Provide technical documentation in English. |
| RNF-021 | Supply Chain | Generate an SBOM for releases. |
| RNF-022 | Supply Chain | Verify dependencies and vulnerabilities. |
| RNF-023 | Resilience | Support partial results and individual failures. |
| RNF-024 | Compatibility | Semantically version public interfaces. |
| RNF-025 | Operational Ethics | Restrict audits to authorized environments. |

**Total:** 84 functional + 25 non-functional = 109 requirements.

## 2.5 PQC readiness and evidence model

Assess cryptographic capability, observed security and policy compliance separately.

| Dimension | Initial experimental weight |
|---|---:|
| Key Exchange | 30% |
| Host Authentication | 20% |
| User Authentication | 15% |
| Symmetric Encryption | 10% |
| Integrity Protection | 5% |
| Algorithm Negotiation | 10% |
| Key Lifecycle | 5% |
| Crypto Agility | 5% |
| **Total** | **100%** |

The weights are experimental engineering parameters, not a NIST-certified methodology. Calibration is planned for the assessment phase.

### Assessment states

| State | Meaning |
|---|---|
| VERIFIED | Requirement validated with sufficient evidence |
| SUPPORTED | Capability identified but not necessarily used |
| PARTIAL | Partial fulfillment |
| UNSUPPORTED | Confirmed incompatibility |
| UNKNOWN | Insufficient evidence |
| NOT_APPLICABLE | Dimension does not apply |

### Evidence levels

| Level | Designation | Meaning |
|---|---|---|
| E0 | Unknown | Insufficient evidence |
| E1 | Advertised | Algorithm announced by the device |
| E2 | Negotiated | Algorithm actually negotiated |
| E3 | Validated | Cryptographic operation validated in a controlled context |
| E4 | Policy Verified | Validated operation meets the defined cryptographic policy |

The F01 conceptual simulator assigns 1 to validated, 0.5 to partial, 0 to incompatible and excludes unknown dimensions from the observed-score denominator. It reports observed score, weighted coverage, and proven points over the total. In the F01 default scenario, the dimension values in the order above are `[1, unknown, unknown, 1, 1, 0.5, unknown, 0.5]`. The mathematical refinement in F02 also handles non-applicability and undefined scores; see [Section 3.8](../architecture/overview.md#38-readiness-engine-mathematics).

Critical requirements must be evaluated independently of the aggregate. A high score cannot compensate for a key exchange or authentication mechanism that violates mandatory policy. Unknown dimensions are not approved.

## 2.6 Risk classification

Assess conventional cryptographic risks and quantum-related risks on independent axes.

| Severity | Example condition |
|---|---|
| Critical | Mandatory policy violation on a critical asset |
| High | Absence of PQC key exchange for long-lived sensitive data |
| Medium | Hybrid compatibility available but not required |
| Low | Recommended improvement without immediate violation |
| Informational | Capability or configuration information |
| Unknown | Insufficient evidence for classification |

Illustrative synthetic risk record:

```json
{
  "risk_id": "PQC-KEX-001",
  "asset": "core-router-01",
  "category": "quantum_exposure",
  "severity": "high",
  "dimension": "key_exchange",
  "evidence_level": "E2",
  "observed_algorithm": "curve25519-sha256",
  "policy_status": "non_compliant",
  "recommendation": "Evaluate hybrid PQC support",
  "ruleset_version": "1.0.0"
}
```

## 2.8 Declarative policies

Conceptual policy example from F01 (not a claim of supported algorithm availability):

```yaml
version: "1.0"
metadata:
  name: strict-pqc
  description: Require hybrid PQC key exchange
key_exchange:
  required: true
  allowed:
    - mlkem768x25519-sha256
host_authentication:
  require_verified_identity: true
  require_pqc: true
user_authentication:
  require_pqc: true
encryption:
  allowed:
    - aes256-gcm@openssh.com
    - chacha20-poly1305@openssh.com
security:
  allow_downgrade: false
  allow_unknown_hosts: false
assessment:
  unknown_result: fail
```

| Built-in profile | Purpose |
|---|---|
| `discovery` | Diagnostics without policy enforcement |
| `baseline` | Minimum conventional security requirements |
| `pqc-transition` | Controlled transition; require approved hybrid KEX |
| `pqc-strict` | Require specified PQC key exchange and authentication |
| `custom` | Operator-defined policy |

Strict policies fail explicitly where a mandatory requirement is unsupported or cannot be verified. Enforcement rules and precedence are defined in F02.

## 2.9 Inventory and conceptual data model

Example using documentation-only IP addresses:

```yaml
version: "1.0"
groups:
  core_network:
    criticality: critical
    hosts:
      - name: core-router-01
        address: 192.0.2.10
        port: 22
        vendor: example-vendor
  linux_servers:
    criticality: high
    hosts:
      - name: linux-prod-01
        address: 192.0.2.20
        port: 22
        platform: linux
```

Inventories do not store passwords, passphrases or private key contents.

| Conceptual entity | Attributes |
|---|---|
| Asset | ID, hostname, address, port, criticality, group |
| Policy | ID, version, rules, profile, requirements |
| Assessment | ID, asset ID, timestamp, status, ruleset version |
| Algorithm Evidence | Algorithm, category, level, source, result |
| Risk Finding | Severity, dimension, evidence, recommendation |
| Benchmark Run | Algorithm, repetitions, environment, metrics |
| Report | Schema version, findings, coverage, generation time |

F02 specifies the logical persistence model.

## 2.10 Operational flows

### Cryptographic audit

```mermaid
flowchart TD
    A[Receive authorized target] --> B[Validate input and limits]
    B --> C[Collect SSH capabilities]
    C --> D[Perform controlled negotiation tests]
    D --> E[Classify evidence]
    E --> F[Assess risks and policies]
    F --> G[Generate report]
```

### Connection with mandatory policy

```mermaid
flowchart TD
    A[qssh connect] --> B[Validate policy and client]
    B --> C{Requirements satisfied?}
    C -->|No| D[Block connection and explain reason]
    C -->|Yes| E[Execute OpenSSH with restrictive policy]
    E --> F[Session only if negotiation and authentication succeed]
```

Preflight validation does not replace effective enforcement during negotiation.

## 2.11 Security requirements and controls

| Threat | Planned control |
|---|---|
| Harvest Now, Decrypt Later | Hybrid or PQC key exchange |
| Cryptographic downgrade | Explicit algorithm restrictions |
| Man-in-the-middle | Server identity verification |
| Command injection | Structured arguments and no shell |
| Credential leakage | Redaction and exclusion of secrets from logs |
| Malicious SSH configuration | Validate effective configuration |
| Resource exhaustion | Concurrency limits and timeouts |
| Supply-chain attack | Dependency verification, SBOM and CI |
| Security false positives | Evidence-based classification |
| Report tampering | Traceability and integrity controls |
| Tool abuse | Explicit scope and operational limits |
| Cryptographic obsolescence | Versioned algorithm catalog |

Consider `ProxyCommand`, `LocalCommand`, `Match exec` and other directives that may cause local side effects. F02 defines the formal threat model and process controls.

## 2.12 Laboratory and metrics

The laboratory supports tests without depending on third-party servers, using Docker, OpenSSH and Linux NetEm. The F01 design includes a classical KEX host, a hybrid KEX host and a strict-policy host, with a controlled network (latency, jitter, loss, bandwidth). The refined F02 laboratory is described in [Section 3.16](../research/methodology.md#316-experimental-laboratory-architecture).

| Synthetic network scenario | Simulated RTT | Packet loss |
|---|---:|---:|
| Local area network | 1 ms | 0% |
| Metropolitan network | 10 ms | 0% |
| Regional network | 30 ms | 0.1% |
| Long-distance network | 100 ms | 0.5% |
| Degraded mobile network | 150 ms | 1% |
| High-latency satellite link | 600 ms | 0.5% |

The parameters are synthetic, not real measurements of commercial networks.

| Metric | Unit |
|---|---|
| Connection establishment latency | ms |
| Key exchange latency | ms |
| Authentication latency | ms |
| Handshake overhead | bytes |
| CPU time | ms |
| Peak memory | MiB |
| Connection success rate | % |
| Connection throughput | connections/s |
| Latency percentiles | P50, P95 and P99 |
| Statistical dispersion | Standard deviation and IQR |

Distinguish KEX timing from total session establishment. Publish specific metrics only where instrumentation permits correct measurement.

## 2.13 Testing and quality gates

| Category | Scope |
|---|---|
| Unit | Rules, models, parsing and classification |
| Integration | OpenSSH, persistence and laboratory |
| E2E | Complete CLI workflows |
| Security | Downgrade, injection, secrets and identity |
| Contract | JSON, YAML, Python API and exit codes |
| Regression | Preservation of approved behavior |
| Performance | Resource consumption and benchmarks |
| Compatibility | Python and OpenSSH versions |
| Property-based | Unexpected inputs and invariants |
| Packaging | Installation and execution of distributed package |

```mermaid
flowchart TD
    A[Format check] --> B[Lint]
    B --> C[Static type checking]
    C --> D[Unit tests and coverage]
    D --> E[Integration tests]
    E --> F[Security checks]
    F --> G[Package build]
    G --> H[Installation smoke test]
    H --> I[Release approval]
```

Publication to PyPI is not allowed before mandatory gates pass.

### Success indicators

| Indicator | Target |
|---|---|
| Core coverage | At least 90% |
| Critical security tests | 100% passing |
| Silent downgrades in tests | Zero |
| Known unresolved critical vulnerabilities | Zero |
| Inconclusive audits | Explicitly identified |
| Credentials exposed in tests | Zero |
| Package installation | Validated in a clean environment |
| Compatibility | Linux x86-64 and ARM64 |
| Structured reports | Versioned contracts |
| Experiments | Reproducible |
| CI/CD | Automated |
| Documentation | Reviewed and versioned |

Latency, throughput and resource-consumption targets will be set after an experimental baseline exists, not before measurement.

## 2.14 Initial project risk register

| ID | Risk | Impact | Mitigation |
|---|---|---|---|
| R01 | Incompatible legacy equipment | High | Inventory and migration planning |
| R02 | Evolution of PQC standards | High | Versioned catalog and crypto agility |
| R03 | OpenSSH version differences | High | Dynamic capability detection |
| R04 | Insufficient authentication evidence | High | Explicit inconclusive states |
| R05 | False sense of security | High | Gates independent of score |
| R06 | Unstable parsing of OpenSSH output | High | Adapters and compatibility tests |
| R07 | Sensitive information exposure | High | Sanitization and data minimization |
| R08 | Excessive scope growth | Medium | CLI-first development |
| R09 | Excessive token consumption | Medium | Incremental prompts and quality gates |
| R10 | Unavailable PyPI name | Low | Check before publication |
| R11 | Inconsistent benchmarks | High | Experimental control and repeatability |
| R12 | Unauthorized audits | High | Explicit scope and operational controls |

F01 also approved the documentation strategy, normative references, development economy policy and F02 plan, consolidated in Sections 3–6.
