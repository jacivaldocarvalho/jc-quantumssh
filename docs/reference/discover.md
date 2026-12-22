# qssh discover

Read the public SSH identification and initial algorithm advertisement from one explicitly authorized address. Supply the address only after confirming the endpoint and port are within scope.

```sh
qssh discover 192.0.2.10 --authorized --port 2222
qssh discover 2001:db8::10 --authorized --timeout 2 --attempts 2 --format json
```

The examples use documentation addresses. The command accepts one numeric IPv4 or unscoped IPv6 address and rejects hostnames, address ranges, multicast, wildcard addresses, and IPv4-mapped IPv6. IPv6 link-local endpoints require a zone and are outside this interface. The port range is 1–65535, the per-attempt timeout is 0.1–10 seconds, and the attempt limit is 1–3. Defaults are TCP port 22, two seconds, and one attempt. An attempt ends when the advertisement is collected, a response fails validation, or the deadline expires. Only failures before a TCP connection succeeds can trigger another attempt.

## Output and evidence

| Result | Meaning |
| --- | --- |
| Exit `0` | A valid initial proposal was collected. The report records E1 evidence. |
| Exit `2` | Invalid arguments, missing authorization, or an invalid bundled catalog. No connection was made. |
| Exit `5` | No TCP connection succeeded within the attempt limit. |
| Exit `9` | TCP connected, but identification or the first proposal could not be validated. Available identification is retained. |

The JSON report records the normalized target, observation time, attempt outcomes, sanitized identification, advertised protocol version, catalog version, and the advertised lists. With `--format json`, an invalid packaged catalog returns a structured error. Argument errors go to standard error. The identification field retains the protocol and software token, excluding pre-banner lines and optional comments. TCP connectivity alone does not establish SSH availability.

Proposals preserve order and direction for KEX, host-key algorithms, ciphers, separate MACs, and compression. KEX extension markers are identified separately from actual algorithms in the KEX list. Catalog matches can describe known identifiers, and unknown entries retain their exact advertised names. No proposal is labeled as locally supported or negotiated. Host identity and user authentication remain unverified. E1 describes an unauthenticated advertisement, which can be false or altered in transit. [Controlled negotiation](negotiate.md) is a separate E2 operation.

## Architecture and limits

The local side continues to use OpenSSH through [qssh doctor](doctor.md) and [qssh algorithms](algorithms.md). The remote use case uses the same [catalog](algorithms.md#versioned-catalog) and the `SSHDiscoveryProvider` port. OpenSSH's `ssh -Q` and `ssh -G` query the local client, and `ssh-keyscan` gathers host keys. Neither offers a mode that stops immediately after reading the server's initial KEXINIT advertisement. The discovery adapter therefore uses a bounded TCP reader for the two public structures. [OpenSSH client manual](https://man.openbsd.org/ssh.1) · [OpenSSH ssh-keyscan manual](https://man.openbsd.org/ssh-keyscan.1)

The adapter accepts SSH 2.0 and 1.99 compatibility banners, sends a fixed SSH 2.0 identification line, and reads the first cleartext binary packet. It validates framing, padding, name lists, and packet boundaries. It closes the socket once the advertisement is collected or rejected. It does not send KEXINIT, any key material, an authentication request, or a remote command. [RFC 4253, sections 4, 6 and 7.1](https://www.rfc-editor.org/rfc/rfc4253.html) · [RFC 4251, sections 5 and 6](https://www.rfc-editor.org/rfc/rfc4251.html)

The limits are 4,096 pre-banner bytes, a 255-byte identification line, one binary packet of at most 35,000 bytes, a 32,768-byte payload, and at most 256 identifiers per list of at most 64 bytes each. The TCP connect, reads, and identification write share one monotonic deadline per attempt. A server that requires additional pre-KEX messages or waits for client KEXINIT yields a partial result. Raw frames, cookies, comments, and peer error messages are excluded from the report.

See the [F03.4 laboratory run](../../labs/f04.3-evidence.md) for positive and negative F04.3 evidence.

```mermaid
flowchart TD
    CLI["qssh discover"] --> SCOPE["Validate one authorized endpoint"]
    SCOPE --> CATALOG["Validate bundled catalog"]
    CATALOG --> PORT["SSHDiscoveryProvider"]
    PORT --> TCP["Bounded TCP connection"]
    TCP --> BANNER["Read public server identification"]
    BANNER --> ID["Send fixed client identification"]
    ID --> PROPOSAL["Read and validate first public KEXINIT"]
    PROPOSAL --> CLOSE["Close socket"]
    CLOSE --> E1["Report E1 with catalog metadata"]
    TCP -->|No connection within attempt limit| FAIL["Report communication failure"]
    BANNER -->|Invalid or unsupported| PARTIAL["Close and report partial discovery"]
    PROPOSAL -->|Invalid or unavailable| PARTIAL
```
