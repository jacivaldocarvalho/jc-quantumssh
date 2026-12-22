# F04 technical acceptance

F04 delivers local discovery, an algorithm catalog, unauthenticated remote advertisements, controlled SSH key exchange, and a consolidated single-endpoint audit. The [F01 PRD](../product/prd.md#23-functional-requirements) remains the source of approved requirements. Final review of this consolidation is pending.

| Requirement | Verified outcome |
| --- | --- |
| RF-001 | `doctor` reports the operating system and architecture. |
| RF-002 | `doctor` validates the system OpenSSH path and identifies the executable version. |
| RF-003 | `doctor` collects local OpenSSH algorithm lists. |
| RF-004 | `doctor` distinguishes available, missing, untrusted, and unverified dependencies. |
| RF-005 | `doctor` reports only allowlisted fields from the effective managed configuration. |
| RF-006 | `doctor` retains limitations when discovery fails or is incomplete. |
| RF-007 | `doctor` emits a versioned JSON report with stable exit statuses. |
| RF-008 | `algorithms` identifies local KEX and effective KEX settings. |
| RF-009 | `algorithms` identifies the local host signature role separately. |
| RF-010 | `algorithms` records the local user signature role where observable. Remote user authentication remains unverified. |
| RF-011 | `algorithms` identifies local ciphers and their configured state. |
| RF-012 | `algorithms` identifies separate MACs and classifies integrated cipher integrity in catalog metadata. |
| RF-013 | The versioned catalog classifies known entries while preserving unknown and experimental entries. |
| RF-014 | Audit retains local capabilities, remote E1 advertisements and independent E2 exchange evidence in separate sections. |
| RF-015 | `discover` distinguishes TCP reachability from observed SSH identification. |
| RF-016 | `discover` validates and reports the advertised protocol version. |
| RF-017 | `discover` reads the first server KEXINIT, retaining exact identifiers and direction. |
| RF-018 | `negotiate` uses OpenSSH with a specified KEX and verifies the exact selection, trusted host identity and both NEWKEYS events. |
| RF-019 | Authorized remote commands accept and validate a custom port. Lab verification used port 2222. |
| RF-020 | Discovery and negotiation enforce per-attempt time, response and attempt limits. |
| RF-021 | Remote reports retain evidence source, observation time, attempts, and sanitized limitations. |

## Validation evidence

- Local diagnostics and catalog tests cover dependency and process failures, aliases, unknown identifiers, and invalid catalog input. The [F04 traceability entries](../roadmap/traceability.md) link the corresponding code paths and command contracts.
- The isolated lab produced E1 and independent E2 results on the classical, hybrid NTRU and hybrid ML-KEM profiles. Closed ports, malformed advertisements, wrong or missing host pins, and incompatible algorithms produced the expected negative results. See [F04.3](../../labs/f04.3-evidence.md), [F04.4](../../labs/f04.4-evidence.md) and [F04.5](../../labs/f04.5-evidence.md).
- The consolidation ran 139 tests on Python 3.12.3 and 3.14.11 with 98.47% and 98.37% coverage respectively. Frozen synchronization, local quality gates, package builds, and clean installation passed on both versions.
- The [demo notes](../assets/demos/README.md) explain the capture and sanitization of the three CLI recordings.

## Limits

Remote commands accept one authorized numeric IP at a time. E1 remains unauthenticated even when a later independent transport verifies E2. E2 covers the key exchange and host identity in that transport. It does not establish successful remote user authentication. Live verification used Linux amd64 and the pinned lab build. The OpenSSH diagnostics used for E2 can vary across builds. Readiness, risk, policy, and package publication remain later-phase work.
