# Persistence and data contracts

## 3.12 Local persistence and public data contracts

```mermaid
erDiagram
    ASSET_GROUP ||--o{ ASSET : contains
    ASSET ||--o{ ASSESSMENT : receives
    ASSESSMENT ||--o{ EVIDENCE : contains
    ASSESSMENT ||--o{ RISK_FINDING : produces
    POLICY ||--o{ ASSESSMENT : evaluates
    ASSET ||--o{ BENCHMARK_RUN : targets
    BENCHMARK_RUN ||--o{ BENCHMARK_SAMPLE : records
    ASSESSMENT ||--o{ REPORT : generates
    RULESET ||--o{ ASSESSMENT : governs
```

| Entity/table | Responsibility |
|---|---|
| `asset_groups` | Asset grouping |
| `assets` | Inventory |
| `assessments` | Assessment history |
| `evidence` | Structured evidence |
| `risk_findings` | Identified risks |
| `policies` | Policy references and versions |
| `rulesets` | Rule versions |
| `benchmark_runs` | Experimental executions |
| `benchmark_samples` | Collected samples |
| `reports` | Report metadata |

Use SQLite without a database server. Follow XDG conventions for Linux local directories:

```text
~/.config/jc-quantumssh/
    config.yaml
    policies/
~/.local/share/jc-quantumssh/
    quantumssh.db
~/.local/state/jc-quantumssh/
    logs/
~/.cache/jc-quantumssh/
```

Restrict permissions on the database and local files. SQLite is not an encryption-at-rest mechanism; sensitive inventory information may need additional OS-level protection.

Version contracts independently:

| Contract | Example version |
|---|---|
| Package | `0.1.0` |
| Inventory schema | `1.0` |
| Policy schema | `1.0` |
| Report schema | `1.0` |
| Cryptographic catalog | `1.0.0` |
| Risk ruleset | `1.0.0` |
| Database schema | `1` |

The examples are versioning conventions, not actual release versions. Preserve F01 exit codes for audit, diagnostic and assessment commands, and the refined `qssh connect` semantics in [Section 2.7](../reference/cli.md#27-preliminary-cli-contract).
