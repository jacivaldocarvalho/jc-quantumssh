# CLI contract

## 2.7 Preliminary CLI contract

| Command | Purpose |
|---|---|
| `qssh doctor` | Environment diagnostics |
| `qssh algorithms` | Local cryptographic inventory |
| `qssh audit` | Individual audit |
| `qssh scan` | Inventory audit |
| `qssh assess` | Readiness assessment |
| `qssh risk` | Risk query |
| `qssh policy validate` | Policy validation |
| `qssh policy check` | Compliance assessment |
| `qssh connect` | Secure connection |
| `qssh inventory` | Asset management |
| `qssh report` | Report generation |
| `qssh benchmark` | Performance experiments |
| `qssh migrate plan` | Migration planning |
| `qssh version` | Version information |

### Exit codes

| Code | Meaning |
|---:|---|
| 0 | Operation completed successfully |
| 1 | Generic operational error |
| 2 | Invalid arguments or configuration |
| 3 | Policy violation |
| 4 | Unavailable dependency |
| 5 | Communication failure |
| 6 | Inconclusive assessment |
| 7 | Identity verification failure |
| 8 | Incompatible cryptographic capability |
| 9 | Partial result |

For `qssh connect`, F02 refines these semantics: use internal codes before execution of OpenSSH; preserve native OpenSSH codes after transferring control. Identify the error origin in diagnostic messages and document the distinction for pipelines.
