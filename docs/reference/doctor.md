# qssh doctor

Inspect the local OpenSSH environment on Linux x86-64 or ARM64.

```sh
qssh doctor
qssh doctor --format json
qssh doctor --help
```

The terminal output lists the operating system, architecture, Python version, OpenSSH dependency status, detected executable and version, locally available algorithms, effective managed configuration, and any diagnostic limitations. JSON output writes one document to standard output with the same result, including partial and unavailable-dependency reports. Argument errors are reported by the CLI on standard error.

## Exit codes

| Code | Interpretation |
| ---: | --- |
| 0 | All local diagnostics completed. |
| 2 | Invalid CLI arguments. |
| 4 | The required OpenSSH executable is missing, untrusted, or could not be verified as OpenSSH. |
| 9 | The environment is unsupported or at least one capability or configuration probe failed after verifying the executable. Available results are retained. |

## JSON contract

| Field | Meaning |
| --- | --- |
| `schema_version` | Diagnostic schema version, currently `1.0`. |
| `os`, `architecture`, `python_version` | Local runtime information. |
| `exit_code` | Matches the command's process status. |
| `openssh.status` | Required dependency status. Possible values are `available`, `missing`, `untrusted`, `unverified`, and `not_checked`. |
| `openssh.executable`, `openssh.version` | Verified executable location when available and parsed OpenSSH version token. Unavailable values are null. |
| `openssh.algorithms` | Successful local `ssh -Q` queries indexed by `kex`, `key`, `sig`, `cipher`, and `mac`. Entries retain OpenSSH's discovery order with duplicates removed. |
| `openssh.effective_config` | Allowlisted fields from the managed `ssh -G` view. Empty when the configuration probe cannot be verified. |
| `openssh.limitations` | Diagnostic records containing the affected `check` and a stable `reason`. Raw process output is excluded. |

## Collection boundaries

The adapter selects `/usr/bin/ssh` directly. The executable must be a regular, root-owned, executable file, with root-owned parent directories. Group- or world-writable paths and symlinks are rejected. This check establishes a local path trust boundary. Package provenance and integrity verification are outside its scope.

Commands use fixed arguments with `-F none`, a minimal environment, and closed standard input. The configuration probe uses `-G` and a fixed `doctor.invalid` placeholder with canonicalization disabled. It reports the effective **managed** profile with user and system SSH configuration files excluded. Identity and host-key file paths, account names, proxy commands, and raw diagnostics are omitted. The [OpenSSH manual](https://man.openbsd.org/ssh.1) describes the `-F`, `-G`, and `-Q` modes.

The runner bounds each query to two seconds and 64 KiB of combined standard output and error, with process cleanup on failure. Diagnostic results describe the local executable. Remote observations, negotiation, and cryptographic classification belong to later phases.

```mermaid
flowchart TD
    CLI["qssh doctor"] --> USE["Environment discovery use case"]
    USE --> OS["Check local platform"]
    OS -->|Supported| PORT["SSHCapabilityProvider"]
    OS -->|Unsupported| REPORT["Structured report"]
    PORT --> ADAPTER["OpenSSH discovery adapter"]
    ADAPTER --> TRUST["Verify system executable path"]
    TRUST -->|Verified| RUNNER["ProcessRunner with timeout and output bound"]
    TRUST -->|Missing or untrusted| REPORT
    RUNNER --> LOCAL["OpenSSH local version, algorithm, and configuration queries"]
    LOCAL --> PARSE["Validate results and retain allowlisted fields"]
    PARSE --> REPORT
    REPORT --> TEXT["Terminal output"]
    REPORT --> JSON["JSON output"]
```
