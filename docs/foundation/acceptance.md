# F03 foundation technical acceptance

This record covers the foundation deliverables and technical evidence. Final phase acceptance remains subject to review.

| Phase | Technical result | Evidence |
| --- | --- | --- |
| F03.1 | Repository and governance established | [Local governance](#local-governance) |
| F03.2 | Approved English baselines recorded and versioned | [Documentation index](../README.md), [traceability](../roadmap/traceability.md) |
| F03.3 | Frozen Python environment, quality gates, package build, and clean install established | [Development workflow](../development/setup.md) |
| F03.4 | Isolated classical, hybrid NTRU, and hybrid ML-KEM laboratory brought up and torn down | [Lab configuration and lifecycle](../../labs/README.md) |
| F03.5 | Three strict, independent sessions negotiated the required KEX and authenticated with classical Ed25519 | [Negotiation evidence](../../labs/f03.5-evidence.md) |
| F03.6 | Hybrid host and user signatures assessed separately and found unavailable in the pinned image | [Signature capability evidence](../../labs/f03.6-evidence.md) |
| F03.7 | Selected negative controls produced the expected native OpenSSH outcomes | [Control evidence](../../labs/f03.7-evidence.md) |
| F03.8 | Three warm-ups and 15 measured invocations validated the data collection path | [Method and results](../../labs/f03.8-evidence.md), [raw samples](../../labs/f03.8-samples.json) |

The [roadmap acceptance criteria](../roadmap/roadmap.md#f03-acceptance-criteria) define the foundation checks. The [diagrams](diagrams.md) describe how the lab and validation fit together. The [reference verification](reference-verification.md) records the standards and version checks.

## Local governance

F03.9.2 moved `AGENTS.md` and `.agquantumssh/` out of the tracked tree. The main prompt, specialist index, and 12 profiles remain available in the existing local checkout. A fresh clone of the current branch omits these files. Earlier commits retain their original contents.

## Licensing amendment

F03.9.1 adopted the [MIT License](../../LICENSE) for the project and added [author attribution](../../README.md#author). The [F00 product vision](../product/vision.md) records the original licensing decision.

## Consolidation checks

- Frozen synchronization, lint, formatting, typing, tests, coverage checks, Bandit, dependency audit, package build, and clean wheel installation passed locally on Python 3.12.3 and 3.14.11.
- The build now uses the interpreter from the synchronized environment so the build backend is resolved consistently across the matrix.
- A Mermaid 13.0.0 parser accepted all 21 diagrams in the publication set.

## Residual risks and limitations

| Area | Residual limitation | Reassessment |
| --- | --- | --- |
| Hybrid authentication | The tested image lacks hybrid host and user signatures. The strict authentication profile remains unavailable. | Evaluate a separately authorized, pinned build and verify both authentication roles before changing the status. |
| SSH policy integration | Native SSH behavior is established for selected lab cases. Python policy evaluation, CLI argument construction, and public exit-code mapping still require evidence. | Validate in the corresponding implementation phases. |
| Lab supply chain | The base image and OpenSSH packages are pinned. Transitive resolution depends on signed Debian indexes and on package availability. | Refresh pins under review and rerun the lab evidence when its inputs change. |
| Experimental validity | The proof of concept measures the full Compose invocation on one Linux amd64 environment with limited samples. | Use controlled instrumentation and the approved experimental workload before drawing performance conclusions. |
| Operational and release readiness | Product capabilities, production security assurance, and PyPI readiness remain outside this foundation record. | Follow the later roadmap gates and release approvals. |

The [threat register](../security/threat-register.md) retains the approved planned controls and initial risks. The [baseline limitations](../reference/sources.md#62-open-issues-and-limitations) distinguish assumptions from verified results.
