# Experimental methodology

## 3.16 Experimental laboratory architecture

```mermaid
flowchart TD
    subgraph L[Isolated Docker Lab]
        B[Benchmark Client: OpenSSH and Python Harness] --> N[Network Emulation: Linux Traffic Control / NetEm]
        N --> C[Classical: X25519]
        N --> H[Hybrid: ML-KEM]
        N --> X[Experimental: PQC Signatures]
        C --> R[Experimental Results: Latency, CPU, Memory, Evidence]
        H --> R
        X --> R
    end
```

### Server profiles

| Profile | Key exchange | Authentication |
|---|---|---|
| `classical` | X25519 | Ed25519 |
| `hybrid-ntru` | NTRU Prime + X25519 | Ed25519 |
| `hybrid-mlkem` | ML-KEM + X25519 | Ed25519 |
| `hybrid-signature` | ML-KEM + X25519 | ML-DSA + Ed25519 |
| `incompatible` | Classical KEX | Classical |
| `identity-mismatch` | Hybrid | Mismatched identity |

Use the same OpenSSH version with different configurations whenever possible to reduce confounding variables. Older versions are used only for explicit compatibility tests.

Operate in an isolated network using disposable keys, no real credentials and no public exposure. Grant privileges needed for NetEm only to the network emulation component.

The laboratory serves two purposes: validate controls and functionality; measure cryptographic performance under controlled network conditions. F03 validates the environment with a reduced set of scenarios. The complete experimental campaign is reserved for F17–F18.

## 3.17 Experimental methodology

| Independent variable | Initial values |
|---|---|
| KEX | Classical, hybrid NTRU, hybrid ML-KEM |
| Authentication | Classical and experimental hybrid |
| RTT | 1, 10, 30, 100, 150 and 600 ms |
| Packet loss | 0%, 0.1%, 0.5% and 1% |
| Concurrency | 1, 5, 10 and 20 |
| Repetitions | 30 or more per scenario |

The synthetic combined network scenarios from [Section 2.12](../product/prd.md#212-laboratory-and-metrics) are preserved. F02 additionally specifies the parameter ranges above; the exact experimental matrix remains for later validation.

| Dependent variable | Planned instrumentation |
|---|---|
| Total connection time | Monotonic clock |
| CPU time | Process metrics |
| Peak memory | Process metrics |
| Handshake bytes | Controlled capture |
| Success rate | Execution results |
| Throughput | Connections per unit of time |
| KEX latency | Specific instrumentation |
| Authentication latency | Specific instrumentation |

Provide KEX and authentication latency separately only if the observed events can be correctly delimited.

### Experimental workload planning

The conceptual sequential workload calculator is:

- Total runs = number of cryptographic profiles × number of network scenarios × repetitions per scenario.
- Sequential time in minutes = total runs × mean execution time in seconds / 60.

The illustrative F02 defaults are 3 cryptographic profiles, 6 network scenarios, 30 repetitions and 2 seconds per execution: 540 runs and 18 minutes of sequential execution. This estimate excludes setup, warm-up, intervals and result processing; it is not an observed benchmark.

Record versions, hardware, OS, network configuration, execution order, cryptographic parameters, warm-up and raw samples. Do not invent performance results or extrapolate without justification. Report the latency percentiles and dispersion in [Section 2.12](../product/prd.md#212-laboratory-and-metrics) where properly instrumented.
