# qssh algorithms

Inventory algorithms observed in the local OpenSSH client and its effective managed configuration.

```sh
qssh algorithms
qssh algorithms --format json
qssh algorithms --help
```

The command uses the same executable trust checks, shell-free runner, timeouts, output limits, and configuration isolation as [qssh doctor](doctor.md). It accepts no SSH destination or catalog path.

## Evidence sources

| Category | Local support | Effective configuration |
| --- | --- | --- |
| Key exchange | `ssh -Q kex` | `KexAlgorithms` |
| Signatures | `ssh -Q sig` | `HostKeyAlgorithms` for the host role and `PubkeyAcceptedAlgorithms` for the user role |
| Symmetric ciphers | `ssh -Q cipher` | `Ciphers` |
| Separate integrity algorithms | `ssh -Q mac` | `MACs` |

The report includes `ssh -Q key` separately as local key formats. An RSA key format can be used with several signature identifiers. A format listed by OpenSSH does not establish signature support for the same name, possession of a user key, or acceptance by a server. Authenticated encryption modes appear as ciphers with catalog metadata for their integrated integrity. The presence of a configured MAC does not show that a session used it. [OpenSSH client manual](https://man.openbsd.org/ssh.1) · [RFC 8332](https://www.rfc-editor.org/rfc/rfc8332.html) · [OpenSSH transport extensions](https://github.com/openssh/openssh-portable/blob/V_10_0_P2/PROTOCOL)

Each observation retains the exact identifier emitted by OpenSSH. A catalog alias adds classification only. It does not imply that another spelling is supported or configured. Signature settings are observations of the local client, separate from any authentication evidence. Remote advertisements and negotiated algorithms are reported by [discovery](discover.md) and [controlled negotiation](negotiate.md), respectively.

## Structured output and exit codes

| Field | Meaning |
| --- | --- |
| `schema_version`, `catalog_version` | Output schema and packaged catalog revision. Catalog version is null when validation fails. |
| `openssh_version`, `local_key_formats` | Local version and key format observations. Null indicates unavailable evidence. |
| `algorithms` | Observations from the union of successful local queries and managed settings. |
| `algorithms[].local_supported` | Exact identifier membership in the successful capability query. Null means the query did not yield evidence. |
| `algorithms[].effective_configuration` | Exact identifier membership for each relevant managed setting. Null means the setting could not be verified. |
| `algorithms[].classification` | Catalog entry, including the canonical name for a recognized alias. Null means the catalog has no classification for this identifier. |
| `remote_evidence` | Advertisement, negotiation, and authentication values, all null in this local phase. |
| `limitations`, `exit_code` | Sanitized failed checks and the command status. |

Exit `0` means the local inventory completed. Unclassified identifiers remain visible and do not cause a failed discovery status. Exit `2` indicates invalid arguments or an invalid packaged catalog. A catalog failure produces a diagnostic and stops before probing OpenSSH. Exit `4` indicates an unavailable OpenSSH dependency. Exit `9` means discovery was partial or the platform unsupported. JSON mode still emits a structured report for catalog and discovery failures. CLI argument errors go to standard error.

## Versioned catalog

The packaged [SSH catalog](../../src/jc_quantumssh/resources/catalogs/ssh.json) uses schema `1.0` and catalog revision `1.0.0`. Entries identify the category, family, components, quantum classification, specification, lifecycle, aliases, implementation status, and limitations. The loader validates fields, enums, versions, and identifier collisions. Catalog updates ship with reviewed releases.

- Hybrid KEX entries follow published protocol definitions. The NTRU Prime and Curve25519 vendor spellings resolve to the corresponding canonical catalog entries. [RFC 9941](https://www.rfc-editor.org/rfc/rfc9941.html) · [RFC 10042](https://www.rfc-editor.org/rfc/rfc10042.html) · [RFC 8731](https://www.rfc-editor.org/rfc/rfc8731.html)
- The draft-based ML-DSA-44 plus Ed25519 entries retain their experimental maturity classification. The earlier vendor-suffixed form remains a distinct identifier because upstream requires new keys when moving to the unqualified identifier. [OpenSSH release notes](https://www.openssh.org/releasenotes.html) · [IETF draft](https://datatracker.ietf.org/doc/draft-miller-sshm-mldsa44-ed25519-composite-sigs/)
- Lifecycle and family are descriptive metadata. They do not authorize an algorithm, assess a deployment, or indicate what any installed binary will negotiate. Entries without a catalog match remain unknown, including unlisted certificate and vendor identifiers. [IANA SSH parameters](https://www.iana.org/assignments/ssh-parameters/)

```mermaid
flowchart TD
    CLI["qssh algorithms"] --> LOAD["Validate bundled catalog"]
    LOAD -->|Invalid| ERROR["Catalog diagnostic and exit 2"]
    LOAD -->|Valid| PROBE["Reuse controlled OpenSSH discovery"]
    PROBE --> LOCAL["Local capability and key-format lists"]
    PROBE --> CONFIG["Effective managed algorithm lists"]
    LOCAL --> JOIN["Join exact observed identifiers"]
    CONFIG --> JOIN
    JOIN --> CLASSIFY["Attach catalog classification or unknown"]
    CLASSIFY --> REPORT["Terminal or JSON report"]
    REMOTE["Remote evidence unobserved"] --> REPORT
```
