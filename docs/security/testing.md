# Planned security verification

## 3.19 Security testing strategy

| ID | Scenario | Expected result |
|---|---|---|
| ST-001 | Server without PQC KEX | Strict connection blocked |
| ST-002 | Mismatched host key | Connection blocked |
| ST-003 | Unknown host | Strict connection blocked |
| ST-004 | Malicious argument | Input rejected |
| ST-005 | Configuration with local execution | Not executed |
| ST-006 | Remote timeout | Process terminated |
| ST-007 | Excessive response | Limit applied |
| ST-008 | Unknown algorithm | Inconclusive classification |
| ST-009 | Incomplete evidence | No improper approval |
| ST-010 | Credential in diagnostics | Information removed |
| ST-011 | Invalid YAML policy | Policy rejected |
| ST-012 | Multiplexed session | Not reused |
| ST-013 | Invalid catalog | Dependent operation blocked |
| ST-014 | PQC authentication unavailable | Strict policy rejected |
| ST-015 | Agent forwarding | Disabled |
| ST-016 | Remote control sequences | Output sanitized |
| ST-017 | Formulas in CSV fields | Export protected |
| ST-018 | Audit outside scope | Operation rejected |
| ST-019 | YAML with excessive expansion | Input rejected |
| ST-020 | Policy incompatible with client | Explicit failure |

Link these scenarios to the approved functional and non-functional requirements. The listing defines intended tests, not passing test results.
