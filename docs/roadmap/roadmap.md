# Roadmap and foundation acceptance

## 5.1 Consolidated F00–F19 roadmap

| Stage | Phase | Delivery | Status |
|---|---|---|---|
| I — Foundation | F00 | Product vision and scope | Approved |
| I — Foundation | F01 | PRD and requirements | Approved |
| I — Foundation | F02 | Architecture and threat modeling | Approved |
| I — Foundation | F03 | Foundation and experimental laboratory | Technical review recorded; final acceptance pending |
| II — CLI and PyPI | F04 | Discovery and SSH auditing | F04.1–F04.5 implemented; F04.6 technical consolidation recorded, final acceptance pending |
| II — CLI and PyPI | F05 | Assessment and Risk Engine | Planned |
| II — CLI and PyPI | F06 | Policies and secure connection | Planned |
| II — CLI and PyPI | F07 | Inventory and reports | Planned |
| II — CLI and PyPI | F08 | Cryptographic benchmark and migration guidance | Planned |
| II — CLI and PyPI | F09 | Automation, hardening and PyPI publication | Planned |
| III — Web platform | F10 | Backend and API | Planned |
| III — Web platform | F11 | Frontend and dashboard | Planned |
| III — Web platform | F12 | Automation and observability | Planned |
| III — Web platform | F13 | Platform demo publication | Planned |
| IV — Enterprise gateway | F14 | Secure Access Gateway | Planned |
| IV — Enterprise gateway | F15 | Identity and session management | Planned |
| IV — Enterprise gateway | F16 | Enterprise validation and hardening | Planned |
| V — Applied research | F17 | Experiments in heterogeneous networks | Planned |
| V — Applied research | F18 | Analysis of results | Planned |
| V — Applied research | F19 | Technical-scientific article | Planned |

The first public product milestone is F09, an installable and functional Python package independent of the web platform. The scientific article is planned for F19.

## 5.2 F03 subphases

| Subphase | Delivery | Status |
|---|---|---|
| F03.1 | Repository and governance | Approved; existing repository reused |
| F03.2 | Record approved F00, F01 and F02 baselines | Recorded and committed in F03.2.1 |
| F03.3 | Python environment and quality gates | Locally verified |
| F03.4 | Isolated OpenSSH laboratory | Verified on Linux amd64 |
| F03.5 | Classical and hybrid KEX validation | Three profiles verified |
| F03.6 | Experimental PQC authentication validation | Assessed; hybrid signatures unavailable in the pinned image |
| F03.7 | Policies and negative security-control validation | Selected native OpenSSH controls verified |
| F03.8 | Instrumentation proof of concept | Sample collection verified |
| F03.9 | Foundation review, acceptance and publication | [Technical review recorded](../foundation/acceptance.md); final acceptance pending |

### F03 acceptance criteria

- [x] Repository initialized and versioned.
- [x] Main prompt and specialists configured (`AGENTS.md`, `.agquantumssh/`); F03.1 individually approved.
- [x] F00–F02 baselines documented in English.
- [x] Reproducible Python environment.
- [x] Initial quality gates working.
- [x] Isolated Docker laboratory.
- [x] Classical SSH negotiation demonstrated.
- [x] Hybrid SSH negotiation demonstrated.
- [x] Experimental authentication support assessed.
- [x] Downgrade blocking demonstrated.
- [x] Identity verification demonstrated.
- [x] Preliminary instrumentation validated.
- [x] Technical limitations documented.
- [x] No real secrets committed.

Experimental PQC authentication remains subject to technical availability. If not validated, do not claim fulfillment; the corresponding strict profile remains unavailable.

## F04 implementation status

F04.1 covers RF-001–RF-007 through [`qssh doctor`](../reference/doctor.md). F04.2 covers the local scope of RF-008–RF-014 through [`qssh algorithms`](../reference/algorithms.md). F04.3 covers unauthenticated remote discovery under RF-014–RF-017 and RF-019–RF-021 through [`qssh discover`](../reference/discover.md). F04.4 covers RF-018 and supplies negotiated evidence for RF-014 under the RF-019–RF-021 bounds through [`qssh negotiate`](../reference/negotiate.md).

F04.5 composes these results in [`qssh audit`](../reference/audit.md), with E1 by default and an independent E2 probe by explicit request. F05 readiness and risk work remains planned.

F04.6 consolidates RF-001–RF-021 in the [technical acceptance record](../foundation/f04-acceptance.md), with [runtime diagrams](../architecture/f04-runtime.md) and [CLI demonstrations](../assets/demos/README.md).
