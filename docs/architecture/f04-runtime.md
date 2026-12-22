# F04 runtime architecture

F04 separates presentation, application use cases, catalog metadata, and infrastructure adapters. The [architecture decisions](../adr/README.md) define the boundaries. The [technical acceptance record](../foundation/f04-acceptance.md) maps the implemented requirements to evidence.

```mermaid
flowchart LR
    CLI["qssh CLI"] --> APP["Discovery, inventory, negotiation, and audit"]
    APP --> PORTS["Environment, discovery, negotiation, and process ports"]
    APP --> CAT["Versioned catalog and classification"]
    PORTS --> LOCAL["Controlled OpenSSH local queries"]
    PORTS --> AD["Bounded public SSH advertisement reader"]
    PORTS --> SSH["Managed OpenSSH with trusted host pin"]
    LOCAL --> HOST["Local OpenSSH executable"]
    SSH --> HOST
    AD --> PEER["One explicitly authorized endpoint"]
    HOST --> PEER
```

The remote advertisement reader handles only the public identification and initial KEXINIT. OpenSSH performs the controlled key exchange on a separate transport. The application keeps local observations, E1 advertisements and E2 exchanges in distinct report sections, and uses catalog metadata to classify exact identifiers. Refer to the [CLI contract](../reference/cli.md) for command-specific evidence and status rules.

## Docker validation

The [F03.4 lab guide](../../labs/README.md) and [foundation diagrams](../foundation/diagrams.md) describe the reusable deployment and lifecycle. F04 validates the installed client against that deployment without modifying its services. A disposable non-root probe container can join the internal bridge with a read-only package mount and Docker capabilities dropped. Only lab-issued public host pins are passed to that probe for the E2 cases.

```mermaid
sequenceDiagram
    participant O as Operator
    participant Q as qssh audit
    participant L as Local OpenSSH and catalog
    participant S as Authorized lab SSH server
    O->>Q: Authorize one numeric endpoint
    Q->>L: Collect and classify local capabilities
    Q->>S: Discovery transport, client identification only
    S-->>Q: Public identification and KEXINIT
    Q->>Q: Close discovery transport and retain E1
    opt Explicit negotiation with exact KEX and trusted pin
        Q->>S: Separate managed OpenSSH transport
        S-->>Q: Host key and key exchange
        Q->>Q: Require host-pin match, both NEWKEYS and expected auth denial
    end
    Q-->>O: Separate evidence, limitations and status
```

The [discovery](../../labs/f04.3-evidence.md), [negotiation](../../labs/f04.4-evidence.md), and [audit](../../labs/f04.5-evidence.md) records detail the profile results, negative cases, and teardown.
