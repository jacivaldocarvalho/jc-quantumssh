# Software supply chain

## 3.18 Secure software supply chain

```mermaid
flowchart TD
    A[Source Code] --> B[Code Review]
    B --> C[Static Analysis]
    C --> D[Dependency Audit]
    D --> E[Automated Tests]
    E --> F[Package Build]
    F --> G[SBOM and Provenance]
    G --> H[Installation Validation]
    H --> I[Release Approval]
    I --> J[PyPI Trusted Publishing]
```

| Tool | Purpose |
|---|---|
| Ruff | Lint and formatting |
| Mypy | Static typing |
| Bandit | Python security analysis |
| pip-audit | Dependency vulnerability audit |
| Pytest | Automated tests |
| Hypothesis | Property-based testing |
| CycloneDX | SBOM |
| GitHub Actions | Quality gates |
| PyPI Trusted Publishing | Publishing without permanent token |
| OpenSSF Scorecard | Repository-practice assessment |

Require explicit release approval and traceable artifacts; use provenance attestations where supported.
