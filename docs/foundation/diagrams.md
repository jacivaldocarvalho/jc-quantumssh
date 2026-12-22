# Foundation diagrams

## Laboratory architecture

```mermaid
flowchart LR
    Init["Networkless key initializer"] --> Volumes["Project-scoped disposable key volumes"]
    subgraph Bridge["Internal isolated Docker bridge"]
        Client["Non-root OpenSSH client"] --> Classical["Classical SSH server"]
        Client --> NTRU["Hybrid NTRU SSH server"]
        Client --> MLKEM["Hybrid ML-KEM SSH server"]
    end
    Volumes -. "Per-service read-only mounts" .-> Client
    Volumes -.-> Classical
    Volumes -.-> NTRU
    Volumes -.-> MLKEM
```

All services share the pinned image. Server listeners are internal to the bridge. [Lab configuration](../../labs/README.md)

## Laboratory lifecycle

```mermaid
flowchart LR
    Config["Validate Compose configuration"] --> Build["Build the pinned image or reuse the local image"]
    Build --> Start["Start the Compose project"]
    Start --> Init["Generate disposable keys"]
    Init --> Servers["Check server banners"]
    Servers --> Client["Check client identity material"]
    Client --> Runs["Run phase checks"]
    Runs --> Down["Remove containers, network, and key volumes"]
```

[Startup and teardown commands](../../labs/README.md)

## SSH negotiation and authentication

```mermaid
sequenceDiagram
    participant C as OpenSSH client
    participant S as OpenSSH server
    C->>S: Start an independent transport
    C<<->>S: Negotiate the required KEX
    S->>C: Present the Ed25519 host key
    Note over C: Verify the host key against provisioned known_hosts
    C<<->>S: Send and receive NEWKEYS
    C->>S: Authenticate with the disposable Ed25519 identity
    S-->>C: Confirm public-key authentication
    S-->>C: Return the forced command status
```

The hybrid profiles exercised hybrid KEX with Ed25519 host and user authentication. Hybrid signatures remain unavailable in the pinned build. [Negotiation evidence](../../labs/f03.5-evidence.md) and [authentication capability evidence](../../labs/f03.6-evidence.md)

## Negative controls

```mermaid
flowchart LR
    Local["Client-incompatible algorithm or unavailable signature"] --> Reject["Reject locally"]
    Peer["Peer without the required KEX"] --> KEX["Reject before NEWKEYS"]
    Identity["Mismatched or unknown host"] --> Trust["Reject before user authentication"]
    Master["Existing multiplexed transport"] --> Fresh["Require a fresh transport"]
    Agent["Agent forwarding requested"] --> NoSocket["Keep the remote agent socket absent"]
```

[Test IDs, exit statuses, and observations](../../labs/f03.7-evidence.md)

## Instrumentation

```mermaid
flowchart LR
    Warm["One warm-up per profile"] --> Repeat["Five measured rounds with rotated profile order"]
    Repeat --> Clock["Read the host monotonic clock"]
    Clock --> Exec["Run Compose exec through SSH exit"]
    Exec --> End["Read the clock after output collection"]
    End --> Verify["Check KEX, host trust, NEWKEYS, authentication, and exit"]
    Verify --> Record["Store sanitized samples and summaries"]
```

The elapsed time covers the whole invocation, including Compose overhead. [Measurement boundaries and results](../../labs/f03.8-evidence.md)

## Quality gates

```mermaid
flowchart LR
    Sync["Verify lock and synchronize frozen dependencies"] --> Check["Lint, format, types, tests, coverage, and security checks"]
    Check --> Build["Build source distribution and wheel"]
    Build --> Install["Install wheel in a fresh environment and verify import"]
```

CI runs the gates in the Python 3.12 and 3.14 matrix. [Workflow](../../.github/workflows/quality.yml) and [local setup](../development/setup.md)
