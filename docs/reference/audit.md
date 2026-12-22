# qssh audit

Collect local OpenSSH capabilities and public SSH evidence for one explicitly authorized endpoint.

```sh
qssh audit 192.0.2.10 --authorized --port 2222
qssh audit 192.0.2.10 --authorized --port 2222 --format json
qssh audit 192.0.2.10 --authorized --port 2222 --negotiate \
  --kex mlkem768x25519-sha256 --known-hosts ./trusted-hosts --format json
```

Replace the documentation address with the authorized numeric endpoint. The [discovery options](discover.md) define supported addresses, port range, timeouts and attempt limits. The default audit runs local diagnostics, classifies the observed algorithms, and collects E1 from the endpoint. Add `--negotiate` with both `--kex` and `--known-hosts` to request E2. An exact `--host-key-algorithm` can override the default `ssh-ed25519`. Negotiation options without `--negotiate` are rejected before discovery.

## Evidence and isolation

The audit composes the [doctor](doctor.md), [algorithms](algorithms.md), [discover](discover.md), and [negotiate](negotiate.md) use cases. Doctor runs once. Its capability and effective configuration observations feed the inventory, and one validated catalog classifies the report. The E1 adapter reads only public SSH identification and the first KEXINIT; the optional E2 adapter starts a separate managed OpenSSH process and independent transport. The time and attempt bounds apply independently to each remote stage.

E1 remains unauthenticated even when the same endpoint later produces E2. E2 requires the exact KEX and host-key selection, strict pin verification and both trusted OpenSSH NEWKEYS markers. The peer's banner and proposals cannot provide those markers. E2 describes the completed transport exchange. The probe uses no credentials, opens no remote command or forwarding channels and requires the credential-free authentication request to be denied before declaring a successful test. The [negotiation reference](negotiate.md) defines how to provision trusted pins and how failure is reported.

## Report contract

| JSON field | Contents |
| --- | --- |
| `schema_version`, `catalog_version`, `target` | Report schema, catalog revision, and normalized endpoint and bounds. |
| `doctor`, `algorithms` | One local discovery snapshot and its catalog classification. |
| `discovery` | Public advertisement, if available, including its timestamp, attempt outcomes and E1 status. |
| `negotiation` | Separate managed OpenSSH report, including selection, host verification, NEWKEYS, user authentication status, native exit, and E2 evidence where verified. Null when unrequested. |
| `origins` | Data source and transport scope by stage. Transport labels distinguish the stages; each retry may open a fresh TCP connection. |
| `limitations` | Sanitized reasons by stage, including the affected local check or remote attempt number where available. |
| `status`, `exit_code` | Aggregate result and process exit. Status is `complete`, `partial`, or `failed`. A positive local or remote observation is retained even when another stage fails. |

Terminal output identifies each source and lists the stage outcomes, evidence and limitations. Invalid arguments produce CLI errors on standard error. An invalid bundled catalog stops all probes and produces a structured error in JSON mode.

| Exit | Aggregate behavior |
| ---: | --- |
| 0 | Local diagnostics and discovery completed, and any requested negotiation verified E2. |
| 2 | Input, catalog or requested negotiation configuration was invalid. |
| 5 or 9 | If negotiation was not requested, discovery failure keeps its own exit status. If E2 succeeded despite incomplete E1, or local diagnostics are incomplete while remote stages succeeded, return 9. |
| 1, 4, 5, 7, 8 or 9 | A failed requested negotiation takes precedence and retains its [documented exit status](negotiate.md#evidence-and-status). Earlier reports remain available. |

Unknown identifiers stay unclassified. This command does not calculate readiness, risks, compliance, or policy decisions. The [laboratory evidence](../../labs/f04.5-evidence.md) records the profiles and failures verified during F04.5.

```mermaid
flowchart TD
    CLI["qssh audit"] --> VALIDATE["Validate authorization, endpoint and optional negotiation request"]
    VALIDATE --> CATALOG["Validate one packaged catalog"]
    CATALOG --> DOCTOR["Doctor collects local capabilities and configuration"]
    DOCTOR --> ALGORITHMS["Algorithms classifies the same local snapshot"]
    ALGORITHMS --> DISCOVER["Discover collects public E1 on its own transport"]
    DISCOVER --> OPT{"Explicit E2 request?"}
    OPT -->|Yes| NEGOTIATE["Negotiate through OpenSSH with trusted pin on a separate transport"]
    OPT -->|No| REPORT["Consolidate independent evidence, limitations and exits"]
    NEGOTIATE --> REPORT
    REPORT --> OUTPUT["Terminal or JSON"]
```
