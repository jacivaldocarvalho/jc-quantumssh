# Roadmap and foundation acceptance

## 5.1 Consolidated F00–F19 roadmap

| Stage | Phase | Delivery | Status at consolidation |
|---|---|---|---|
| I — Foundation | F00 | Product vision and scope | Approved |
| I — Foundation | F01 | PRD and requirements | Approved |
| I — Foundation | F02 | Architecture and threat modeling | Approved |
| I — Foundation | F03 | Foundation and experimental laboratory | In progress; F03.1 approved |
| II — CLI and PyPI | F04 | Discovery and SSH auditing | Planned |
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
| F03.2 | Record approved F00, F01 and F02 baselines | Next; this document is input |
| F03.3 | Python environment and quality gates | Planned |
| F03.4 | Isolated OpenSSH laboratory | Planned |
| F03.5 | Classical and hybrid KEX validation | Planned |
| F03.6 | Experimental PQC authentication validation | Planned |
| F03.7 | Policies and negative security-control validation | Planned |
| F03.8 | Instrumentation proof of concept | Planned |
| F03.9 | Foundation review, acceptance and publication | Planned |

### F03 acceptance criteria (not yet validated as a whole)

- [ ] Repository initialized and versioned.
- [ ] Main prompt and specialists configured (`AGENTS.md`, `.agquantumssh/`); F03.1 individually approved.
- [ ] F00–F02 baselines documented in English.
- [ ] Reproducible Python environment.
- [ ] Initial quality gates working.
- [ ] Isolated Docker laboratory.
- [ ] Classical SSH negotiation demonstrated.
- [ ] Hybrid SSH negotiation demonstrated.
- [ ] Experimental authentication support assessed.
- [ ] Downgrade blocking demonstrated.
- [ ] Identity verification demonstrated.
- [ ] Preliminary instrumentation validated.
- [ ] Technical limitations documented.
- [ ] No real secrets committed.

Experimental PQC authentication remains subject to technical availability. If not validated, do not claim fulfillment; the corresponding strict profile remains unavailable.
