# CLI demos

These animations show selected JSON fields from executions of the installed
`jc-quantumssh` 0.0.0 wheel. The frames use a monospaced terminal layout and
show the command alongside its result.

| Demo | Execution |
| --- | --- |
| [Local checks](doctor-algorithms.gif) | `qssh doctor` and `qssh algorithms` ran on Linux with Python 3.12 and OpenSSH 9.6p1. |
| [Remote discovery](discover.gif) | `qssh discover` collected unauthenticated E1 evidence in the isolated Docker lab with OpenSSH 10.0p2. |
| [Audit](audit-e1-e2.gif) | The default `qssh audit` collected E1. An explicit audit with a lab-provisioned host pin and a selected KEX also collected E2 using an independent OpenSSH transport. |

The frames omit unshown fields and replace the disposable lab address and
trusted host file path with shell variables. The GIFs contain no credentials or
key material. Follow the [lab setup](../../../labs/README.md) and the
[audit reference](../../reference/audit.md) to reproduce the commands with
your own authorized target and trusted host file.
