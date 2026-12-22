# Component contracts

## 3.5 Component contracts

External components are accessed through Python interfaces, preferably `Protocol`.

| Interface | Responsibility |
|---|---|
| `SSHCapabilityProvider` | Query local capabilities |
| `SSHDiscoveryProvider` | Discover remote cryptographic proposals |
| `SSHNegotiationProvider` | Observe controlled negotiations |
| `SSHConnectionProvider` | Establish policy-controlled connections |
| `ProcessRunner` | Execute external processes |
| `AssetRepository` | Persist and query assets |
| `AssessmentRepository` | Persist assessments |
| `CryptoCatalogProvider` | Load the cryptographic catalog |
| `PolicyProvider` | Load policies |
| `MetricsCollector` | Collect experimental metrics |
| `ReportExporter` | Export results |
| `Clock` | Provide a testable time reference |

Conceptual contract:

```python
from typing import Protocol


class SSHCapabilityProvider(Protocol):
    def discover_local_capabilities(
        self,
    ) -> LocalCapabilities:
        ...
```

The domain receives structured models rather than raw command output. The concrete return model is not defined by this illustrative snippet.
