# CLI contract

The implemented F04 commands use three distinct evidence scopes. [`qssh doctor`](doctor.md) and [`qssh algorithms`](algorithms.md) inspect local capabilities, [`qssh discover`](discover.md) reports an authorized endpoint's public E1 advertisement, and [`qssh negotiate`](negotiate.md) verifies an E2 exchange against a trusted host pin. [`qssh audit`](audit.md) consolidates those reports for one explicitly authorized numeric endpoint, with negotiation by request. The command references define options, JSON contracts, and exit behavior.

## 2.7 Preliminary CLI contract

| Command | Purpose |
|---|---|
| [`qssh doctor`](doctor.md) | Environment diagnostics |
| [`qssh algorithms`](algorithms.md) | Local cryptographic inventory |
| [`qssh discover`](discover.md) | Public SSH discovery for one explicitly authorized endpoint |
| [`qssh negotiate`](negotiate.md) | Controlled key exchange for one explicitly authorized endpoint |
| [`qssh audit`](audit.md) | Single-endpoint evidence collection with optional controlled exchange |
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
