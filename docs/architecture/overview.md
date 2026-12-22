# 3. F02 — Architecture and threat modeling

Architecture Baseline v1.0 was formally approved, including all 22 review items, the 12 ADRs and the 24-threat register. See the [foundation record](../foundation/acceptance.md#local-governance) for governance scope.

## 3.1 Architectural principles

| Principle | Application |
|---|---|
| CLI-first | Prioritize the Python package before the web platform |
| Secure by Design | Incorporate security from conception |
| Secure by Default | Conservative initial configuration |
| Fail Closed | Block operations when mandatory requirements fail |
| Crypto Agility | Allow cryptographic algorithms to evolve |
| Evidence-based Security | Classify security from evidence |
| Separation of Concerns | Separate module responsibilities |
| Dependency Inversion | Isolate the domain from external technologies |
| Least Privilege | Use minimum privileges |
| Defense in Depth | Apply complementary controls |
| Reproducibility | Ensure traceability of experiments |
| Evolutionary Architecture | Evolve toward platform and gateway without rewriting the core |


## 3.3 C4 architecture

- [Level 1 — Context](context.md)
- [Level 2 — Containers](containers.md)
- [Level 3 — Components](components.md)

## 3.4 Refined Python module structure

The approved F02 architecture, with the F03.1 directory-name amendment, is:

```text
jc-quantumssh/
├── .agquantumssh/
├── .github/
│   └── workflows/
├── src/
│   └── jc_quantumssh/
│       ├── __init__.py
│       ├── __main__.py
│       ├── cli/
│       │   ├── commands/
│       │   ├── rendering/
│       │   └── app.py
│       ├── domain/
│       │   ├── assets/
│       │   ├── crypto/
│       │   ├── evidence/
│       │   ├── assessment/
│       │   ├── risk/
│       │   └── policies/
│       ├── application/
│       │   ├── ports/
│       │   ├── use_cases/
│       │   └── dto/
│       ├── infrastructure/
│       │   ├── openssh/
│       │   ├── processes/
│       │   ├── network/
│       │   ├── persistence/
│       │   ├── configuration/
│       │   └── telemetry/
│       ├── benchmark/
│       ├── reporting/
│       ├── resources/
│       │   ├── catalogs/
│       │   ├── policies/
│       │   └── schemas/
│       └── bootstrap.py
├── tests/
│   ├── unit/
│   ├── integration/
│   ├── contract/
│   ├── security/
│   ├── performance/
│   └── e2e/
├── labs/
├── examples/
├── docs/
├── article/
├── AGENTS.md
├── SECURITY.md
├── CONTRIBUTING.md
├── CHANGELOG.md
├── LICENSE
├── README.md
├── Makefile
├── pyproject.toml
└── uv.lock
```

This is the intended architecture, not the current repository inventory. The governance entries identify local files. Create directories as required by each phase; avoid empty files and speculative implementations.

## 3.7 Discovery and evidence architecture

| Mode | Description | Boundary |
|---|---|---|
| Local Discovery | Identify SSH client, algorithms and local capabilities | No remote connection |
| Remote Advertisement | Identify server-advertised cryptographic proposals | No user authentication |
| Negotiation Assessment | Observe negotiated algorithms in a controlled connection | Host identity assessed separately |
| Authenticated Assessment | Validate requirements requiring actual authentication | Authorized credentials required |

### Evidence sources

| Source | Information |
|---|---|
| `ssh -V` | Local version |
| `ssh -Q` | Available algorithms |
| `ssh -G` | Effective configuration, under controlled configuration |
| SSH identification string | Server-advertised identification |
| SSH KEXINIT | Cryptographic proposals |
| OpenSSH diagnostic output | Negotiation information |
| Trusted `known_hosts` | Identity reference |
| Controlled authentication | Authentication evidence |
| Authorized administrative configuration | Policies and key lifecycle |

If a limited parser of public SSH messages is needed to collect proposals, it must not implement cryptography, authentication or secret establishment. Its necessity will be validated in F03.

Illustrative evidence contract:

```json
{
  "schema_version": "1.0",
  "asset_id": "asset-001",
  "dimension": "key_exchange",
  "algorithm": "mlkem768x25519-sha256",
  "evidence_level": "E2",
  "source": "openssh_negotiation",
  "status": "negotiated",
  "host_identity_verified": false,
  "observed_at": "2026-12-22T13:00:00Z",
  "limitations": [
    "Host identity has not been verified"
  ]
}
```

Unauthenticated negotiation evidence is insufficient to assert that an asset fully meets security policy.

### Versioned catalog resource

```yaml
schema_version: "1.0"
catalog_version: "1.0.0"
algorithms:
  - name: mlkem768x25519-sha256
    category: key_exchange
    family: hybrid
    components:
      - ML-KEM-768
      - X25519
    quantum_resistance: designed_to_resist
    specification: RFC10042
    lifecycle: active
```

This F02 sample is illustrative; the approved list of required fields is broader than the abbreviated example.

| Required field | Purpose |
|---|---|
| `name` | Algorithm identifier |
| `category` | Cryptographic category |
| `family` | Classical, hybrid or post-quantum |
| `components` | Cryptographic components |
| `quantum_resistance` | Resistance classification |
| `specification` | Technical reference |
| `lifecycle` | Lifecycle status |
| `aliases` | Alternative identifiers |
| `implementation_status` | Implementation stability |
| `limitations` | Known limitations |

Quantum resistance classification is independent of conventional security and implementation stability. Catalog updates are distributed through reviewed releases; no automatic remote ruleset updates in the MVP.

## 3.8 Readiness engine mathematics

Preserve the experimental weights from F01 ([Section 2.5](../product/prd.md#25-pqc-readiness-and-evidence-model)).

Let:

- $w_i$ be the weight of dimension $i$.
- $s_i$ be the proven fulfillment level of dimension $i$, between 0 and 1.
- $k_i$ indicate availability of sufficient evidence (0 or 1).
- $a_i$ indicate applicability (0 or 1).

**Observed score:**

```math
S = 100 \frac{\sum_i w_i a_i k_i s_i}{\sum_i w_i a_i k_i}
```

**Assessment coverage:**

```math
C = 100 \frac{\sum_i w_i a_i k_i}{\sum_i w_i a_i}
```

**Proven fulfillment over the applicable total:**

```math
A = 100 \frac{\sum_i w_i a_i k_i s_i}{\sum_i w_i a_i}
```

If no dimensions are known, the observed score is undefined, not zero. If no dimensions are applicable, the indicators are not applicable.

The F02 prototype offers validated (1), partial (0.5), incompatible (0), unknown and not applicable. Its initial dimension vector (in the order of [Section 2.5](../product/prd.md#25-pqc-readiness-and-evidence-model)) is `[1, 0, unknown, 1, 1, 1, unknown, 0.5]`. Unknown dimensions do not contribute to the numerator or observed denominator; non-applicable dimensions are excluded from all applicable denominators. Non-applicability requires explicit justification. The prototype's critical gate checks the first three dimensions individually. It is an illustrative mathematical simulator, not a real cryptographic assessment.

### Invariants

- Unknown evidence is not approval.
- Mandatory requirements cannot be compensated by other dimensions.
- Rule changes are traceable.
- An aggregate score is not a probability of resistance to quantum attacks.

## 3.9 Deterministic risk engine

```mermaid
flowchart TD
    E[Evidence Collection] --> C[Crypto Catalog]
    E --> R[Rule Evaluation]
    C --> R
    A[Asset Criticality] --> R
    P[Security Policy] --> R
    D[Data Sensitivity] --> R
    R --> F[Risk Findings]
    F --> S[Severity Classification]
    S --> M[Recommendations]
```

| Code | Risk category |
|---|---|
| `PQC-KEX` | Key exchange vulnerable to quantum threats |
| `PQC-HOST` | Server authentication |
| `PQC-USER` | User authentication |
| `CRYPTO-LEGACY` | Obsolete conventional algorithms |
| `CRYPTO-DOWNGRADE` | Cryptographic policy violation |
| `IDENTITY` | Identity verification issues |
| `KEY-LIFECYCLE` | Inadequate key management |
| `CONFIG` | Insecure configuration |
| `EVIDENCE` | Insufficient evidence |
| `COMPAT` | Operational incompatibility |

The engine is based on declarative rules. Consider asset criticality, data sensitivity and evidence confidence separately. Lack of information is not automatically a confirmed vulnerability.

## 3.20 Evolution toward Platform and Gateway

```mermaid
flowchart TD
    CLI[CLI: Typer] --> CORE[Shared QuantumSSH Core: Catalog, Evidence, Assessment, Risk, Policies]
    WEB[Web Platform: React / FastAPI] --> CORE
    GW[Gateway: Secure Access] --> CORE
    CORE --> LOCAL[Local Adapter: SQLite]
    CORE --> CLOUD[Cloud Adapter: PostgreSQL]
    CORE --> SSH[SSH Adapter: OpenSSH]
```

Use independent deployments and trust boundaries. Core reuse does not imply that existing security controls suffice for new deployments.

The web platform requires a new threat model covering user isolation, SSRF, target authorization, egress control and secrets management. The gateway requires its own assessment of identity, session termination, key custody and protection of every segment of each connection. A PQC-protected gateway segment does not automatically protect a classical or legacy downstream segment.

## 3.21 Documentation architecture

Adopt Docs as Code, organized with inspiration from Diátaxis, and use Mermaid diagrams where useful.

| File/directory | Purpose |
|---|---|
| `README.md` | Product introduction and initial usage |
| `AGENTS.md` | Local development-agent governance |
| `SECURITY.md` | Security policy |
| `CONTRIBUTING.md` | Contribution guidance |
| `CHANGELOG.md` | Version history |
| `docs/README.md` | Documentation index |
| `docs/product/vision.md` | Approved F00 baseline |
| `docs/product/prd.md` | Approved F01 baseline |
| `docs/architecture/overview.md` | General architecture |
| `docs/architecture/context.md` | C4 Context |
| `docs/architecture/containers.md` | C4 Containers |
| `docs/architecture/components.md` | C4 Components |
| `docs/architecture/data-model.md` | Data model |
| `docs/architecture/contracts.md` | Public interfaces |
| `docs/adr/` | Twelve ADRs and index |
| `docs/security/threat-model.md` | STRIDE |
| `docs/security/threat-register.md` | Threat register |
| `docs/security/crypto-policy.md` | Cryptographic governance |
| `docs/security/process-execution.md` | Secure process execution |
| `docs/research/methodology.md` | Experimental methodology |
| `docs/reference/` | CLI and Python library reference |
| `docs/roadmap/roadmap.md` | Planning |
| `docs/roadmap/traceability.md` | Traceability matrix |
| `article/` | Technical-scientific publication |

Technical documentation, code comments and identifiers are written in English. Prompts, execution reports and planning discussions remain in Portuguese. The intended structure does not require empty or premature files. F03.2 establishes the permanent documentation.
