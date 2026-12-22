# C4 Components

### Level 3 — Components

```mermaid
flowchart TD
    PRE[Presentation: CLI Commands and Rendering] --> APP[Application: Use Cases, Orchestration, DTOs]
    APP --> DOM
    APP --> PORTS[Application Ports: SSH, Repository, Clock, Metrics]
    subgraph DOM[Domain]
        E[Evidence Model]
        CAT[Crypto Catalog]
        RISK[Risk Engine]
        POLICY[Policy Engine]
        READY[Readiness Engine]
        ASSET[Asset Model]
    end
    subgraph INFRA[Infrastructure Adapters]
        O[OpenSSH Adapter]
        P[Process Runner]
        DB[SQLite Adapter]
        REP[Report Exporter]
        NET[Network Probe]
        MET[Metrics Collector]
    end
    INFRA -. implements .-> PORTS
```

**Dependency rule:** the domain must not depend on Typer, Rich, SQLite, OpenSSH or communication libraries. External technologies are accessed through replaceable adapters. Assessment must be testable without real connections.
