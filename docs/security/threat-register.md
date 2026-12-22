# Threat register

## 3.15 Threat register

| ID | Threat | Initial risk | Planned control |
|---|---|---|---|
| TH-001 | Harvest Now, Decrypt Later | High | Hybrid KEX |
| TH-002 | Cryptographic downgrade | Critical | Enforcement |
| TH-003 | Fake SSH server | Critical | Host verification |
| TH-004 | Command injection | Critical | Structured arguments |
| TH-005 | Malicious SSH configuration | Critical | Isolated configuration |
| TH-006 | Tampered SSH binary | Critical | Trusted executable |
| TH-007 | Credential leakage | Critical | Minimization and sanitization |
| TH-008 | Policy manipulation | High | Validation and permissions |
| TH-009 | Evidence manipulation | High | Traceability |
| TH-010 | Process exhaustion | High | Operational limits |
| TH-011 | Malformed SSH responses | High | Defensive parsing |
| TH-012 | Compromised dependency | Critical | Supply-chain security |
| TH-013 | Reuse of incompatible session | High | Independent transport |
| TH-014 | Inventory exposure | High | Local protection |
| TH-015 | False PQC classification | High | Evidence-based assessment |
| TH-016 | Cryptographic obsolescence | High | Crypto agility |
| TH-017 | Improper agent forwarding | High | Forwarding disabled |
| TH-018 | Auditing outside authorized scope | High | Scope validation |
| TH-019 | CSV formula injection | Medium | Sanitized export |
| TH-020 | Benchmark manipulation | Medium | Experimental control |
| TH-021 | Attacks through malicious YAML files | High | Safe parsing and limits |
| TH-022 | Terminal output control sequences | High | Remote output sanitization |
| TH-023 | Local workstation compromise | Critical | Least privilege and hardening |
| TH-024 | Failures in PQC primitives | High | Hybrid strategy and updates |

### Preliminary qualitative risk matrix

Risk score = probability × impact, with each axis scored 1–5.

| Probability / Impact | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| 5 | 5 | 10 | 15 | 20 | 25 |
| 4 | 4 | 8 | 12 | 16 | 20 |
| 3 | 3 | 6 | 9 | 12 | 15 |
| 2 | 2 | 4 | 6 | 8 | 10 |
| 1 | 1 | 2 | 3 | 4 | 5 |

The approved visualization classified scores 1–4 as Low, 5–9 as Moderate, 10–15 as High and 16–25 as Critical. This is a preliminary qualitative model; assess the time horizon and data sensitivity without assigning artificial probabilities to quantum threats. The threat-register severities above are initial assessments, not values measured from this matrix. Reassess residual risk after implementation and control testing.
