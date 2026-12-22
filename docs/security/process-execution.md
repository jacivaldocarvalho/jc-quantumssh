# Process execution

## 3.11 Secure OpenSSH process execution

Executing with `shell=False` alone is insufficient: OpenSSH configuration can execute local commands, reuse sessions and forward credentials.

| Control | Planned implementation |
|---|---|
| Command injection | Structured arguments and validation |
| Malicious executable | Explicit trusted binary path |
| External configuration | Product-controlled configuration |
| `ProxyCommand` | Disabled in the managed profile |
| `ProxyJump` | Outside the managed MVP |
| `LocalCommand` | Disabled |
| `Match exec` | Do not load untrusted configurations |
| Agent forwarding | Disabled by default |
| X11 forwarding | Disabled by default |
| Port forwarding | Disabled by default |
| Connection multiplexing | Disabled in managed mode |
| Host verification | Mandatory for authenticated connections |
| Environment variables | Minimal and controlled environment |
| Timeout | Apply to diagnostic operations |
| Process cleanup | Terminate and collect child processes |
| Output limits | Bound memory and output volume |

Use of a local SSH Agent may be authorized without forwarding it to the remote server.

| Execution mode | Behavior |
|---|---|
| Discovery | Non-interactive, no credentials |
| Assessment | Controlled negotiation and evidence |
| Authenticated Assessment | Explicitly authorized authentication |
| Interactive Connection | Interactive terminal |
| Benchmark | Isolated, parameterized execution |

For interactive sessions, evaluate native process replacement to preserve signals, terminal behavior and exit codes.

Managed connections establish an independent transport and do not reuse earlier sessions. A multiplexed connection could otherwise reuse a transport negotiated under a different policy.
