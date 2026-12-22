# Threat model

## 3.13 Threat modeling: protected assets and trust boundaries

### Protected assets

| Asset | Classification |
|---|---|
| SSH credentials | Critical |
| Private keys | Critical |
| Server identities | Critical |
| Cryptographic policies | High |
| Algorithm catalog | High |
| Infrastructure inventory | High |
| Audit evidence | High |
| Reports | High |
| Distributed packages | High |
| Experimental results | Medium |

### Trust boundaries

```mermaid
flowchart TD
    OP[Operator / Automation: CLI arguments, YAML, JSON] -->|TB01| CORE
    subgraph APP[Application Trust Boundary]
        CORE[QuantumSSH Core: Validation, Policies, Assessment]
        CORE -->|TB02| STORE[Local Storage: SQLite / Files]
        CORE -->|TB03| SSH[OpenSSH External Process]
    end
    SSH -->|TB04| REMOTE[Remote SSH Host: Untrusted until verified]
    STORE -->|TB05| REPORTS[Reports / CI/CD: External Consumers]
    SUPPLY[Dependencies / Distribution] -. TB06 .-> APP
```

| Boundary | Principal risk |
|---|---|
| TB01 | Malicious inputs and configurations |
| TB02 | Local data manipulation or disclosure |
| TB03 | Improper process execution |
| TB04 | Untrusted remote servers |
| TB05 | Leakage and incorrect interpretation of reports |
| TB06 | Dependencies and distribution chain |

## 3.14 STRIDE analysis

| Category | Threats | Planned controls |
|---|---|---|
| Spoofing (S) | Fake SSH server; tampered OpenSSH executable; incorrect user identity | Host key verification; trusted binary; native authentication |
| Tampering (T) | Changes to policies; catalog tampering; manipulation of evidence | Schema validation; restrictive permissions; versioning and hashes |
| Repudiation (R) | Denial of operations; reports without origin; unversioned rules | Execution identifiers; structured logs; audit metadata |
| Information Disclosure (I) | Credential leakage; inventory disclosure; sensitive log data | Secret redaction; data minimization; local permissions |
| Denial of Service (D) | Excessive responses; blocked connections; process exhaustion | Timeouts; concurrency limits; output limits |
| Elevation of Privilege (E) | Command injection; executable SSH configurations; abuse of local privileges | No shell; isolated configuration; least privilege |
