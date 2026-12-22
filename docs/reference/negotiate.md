# qssh negotiate

Verify one SSH key exchange with an explicitly authorized endpoint and a previously trusted host key. A completed exchange is reported as E2 evidence.

```sh
qssh negotiate 192.0.2.10 --authorized --port 2222 \
  --known-hosts ./trusted-hosts --kex mlkem768x25519-sha256 --format json
```

Use a verified endpoint in place of the documentation address. The command accepts one numeric IP address and shares the [discovery bounds](discover.md) for port, timeout, and attempts. Specify one exact KEX with `--kex`. The host-key algorithm defaults to `ssh-ed25519` and can be explicitly set to one exact name with `--host-key-algorithm`. The command rejects algorithm lists, wildcards, and modifiers. It uses the in-scope OpenSSH defaults for cipher and MAC selection.

## Trust and transport

Supply a trusted local file with plain `known_hosts` records verified through a separate channel. Use a bare address for port 22 or `[address]:port` for other ports. The file must be regular, owned by the current user or root, and protected from group or other writes. Symlinks, hashed hosts, wildcard or comma-separated host lists, and marker records such as `@cert-authority` and `@revoked` are outside the supported file format. The adapter copies the exact endpoint pins to a private snapshot, ignoring comments and unrelated plain entries. Keep certificate- and revocation-based trust in a separate workflow.

The trusted OpenSSH client receives a managed configuration with `-F none`, strict host-key checking, and the private pin snapshot. Multiplexing, proxies, forwarding, trust updates, and DNS-based trust are disabled. The probe opens no remote command or terminal channel. It uses a synthetic login name and disables credential-based authentication methods, including the agent and identity files. OpenSSH can send its credential-free `none` request after transport setup. The expected test endpoint denies that request. If the endpoint unexpectedly accepts it, or if the probe cannot verify how the attempt ended, the result fails closed. [OpenSSH client manual](https://man.openbsd.org/ssh.1) · [OpenSSH configuration manual](https://man.openbsd.org/ssh_config)

The bounded runner limits each attempt to the requested wall-clock timeout and 64 KiB of combined output. It discards incomplete output on timeout or overflow. A positively identified connection refusal can be retried up to the configured limit. Other failures end the probe.

## Evidence and status

Selection of the required KEX is an intermediate observation. E2 requires the requested KEX and host-key algorithm, a strict match and lookup in the snapshot, both local `NEWKEYS` markers in order, and the expected unauthenticated termination. The native OpenSSH status is reported independently. In the laboratory it is `255` after OpenSSH denies authentication, while the evidence command returns `0` for a verified exchange.

The parser reads source-tagged OpenSSH diagnostics from a bounded stream separate from standard error. It recognizes only the local markers needed to confirm the exchange. A peer banner, initial KEX proposal, selected KEX without the completed exchange, or process exit code alone cannot establish E2. Reports contain sanitized markers, exact observed identifiers, UTC observation time, and catalog classification where available. Raw logs, file paths, and key fingerprints are excluded.

| Exit | Meaning |
| ---: | --- |
| 0 | The required exchange and strict host identity were verified. User authentication was denied as expected. |
| 1 | A local operational error prevented creation or cleanup of the private pin snapshot. |
| 2 | Invalid arguments, missing authorization, invalid catalog, or unusable trust-file format. |
| 4 | The trusted system OpenSSH executable was unavailable. |
| 5 | A communication failure or bounded subprocess timeout. |
| 7 | No matching endpoint pin, or host verification rejected by OpenSSH. |
| 8 | OpenSSH rejected the required KEX or host-key algorithm on the client or peer. |
| 9 | Exchange evidence was incomplete, output exceeded its limit, or authentication was unexpected. |

The current parser is scoped to the verified OpenSSH diagnostic format. Different builds can produce an inconclusive result. `qssh doctor` and `qssh algorithms` remain the sources of local capability; [`qssh discover`](discover.md) remains the source of E1 advertisements. The [laboratory evidence](../../labs/f04.4-evidence.md) documents the verified cases. This command does not produce E3 authentication or policy evidence.

[`qssh audit --negotiate`](audit.md) invokes the same negotiation use case and retains its report and exit status alongside the earlier E1 discovery. The two observations come from independent transports. Host verification or NEWKEYS on the OpenSSH transport cannot validate a prior public advertisement.

```mermaid
flowchart TD
    CLI["qssh negotiate"] --> SCOPE["Validate one authorized endpoint and exact algorithms"]
    SCOPE --> TRUST["Validate and snapshot local host pins"]
    TRUST --> PORT["SSHNegotiationProvider"]
    PORT --> RUN["Run bounded OpenSSH probe with no session channel"]
    RUN --> TRACE["Read isolated OpenSSH diagnostic markers"]
    TRACE --> CHECK{"Exact selection, pin match, both NEWKEYS and authentication denied?"}
    CHECK -->|Yes| E2["Report negotiated KEX and E2"]
    CHECK -->|No| FAIL["Report selection or failure without E2"]
```
