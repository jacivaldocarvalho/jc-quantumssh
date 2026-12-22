# C4 Containers

### Level 2 — Containers

```mermaid
flowchart TD
    subgraph LOCAL[Local Trust Boundary]
        U[QuantumSSH CLI: Typer and Rich] --> C[QuantumSSH Core: Domain, Use Cases, Policies, Evidence, Risk and Assessment]
        C --> D[(SQLite)]
        D --- F[Local Files]
        C --> O[OpenSSH External Process]
    end
    O -->|SSH transport| R[Remote SSH Host: External Trust Boundary]
```

The CLI and Python core are distributed as one unit. OpenSSH runs as an external process. FastAPI, Redis, PostgreSQL and Kubernetes are not mandatory in this stage.
