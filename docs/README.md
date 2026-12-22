# JC QuantumSSH documentation

The approved F00–F02 planning baseline is recorded here. Section numbers follow the source document, `JC-QuantumSSH-Baseline-v1.0.md`. See the [roadmap](roadmap/roadmap.md) for phase allocations and the [traceability matrix](roadmap/traceability.md) for planning links. The [foundation record](foundation/acceptance.md#local-governance) documents the scope of local governance.

## Explanation

- [F04 runtime architecture and Docker validation](architecture/f04-runtime.md)
- [F04 technical acceptance and requirement evidence](foundation/f04-acceptance.md)
- [Foundation technical acceptance](foundation/acceptance.md) and [validation diagrams](foundation/diagrams.md)
- [F00 product vision and scope](product/vision.md)
- [F02 architecture overview](architecture/overview.md)
- C4 views [Context](architecture/context.md), [Containers](architecture/containers.md), and [Components](architecture/components.md)
- [Architecture decisions](adr/README.md)
- [Threat model and STRIDE analysis](security/threat-model.md)

## Reference

- [F01 product requirements and controls](product/prd.md)
- [CLI contract](reference/cli.md), [local environment diagnostics](reference/doctor.md), [local algorithm inventory](reference/algorithms.md), [remote SSH advertisement discovery](reference/discover.md), [controlled SSH negotiation](reference/negotiate.md), and [single-endpoint audit](reference/audit.md)
- [Component and Python interfaces](architecture/contracts.md) and [persistence and public data contracts](architecture/data-model.md)
- [Cryptographic policy](security/crypto-policy.md), [secure process execution](security/process-execution.md), and [software supply chain](security/supply-chain.md)
- [Threat register](security/threat-register.md) and [planned security scenarios](security/testing.md)
- [Normative references and baseline limitations](reference/sources.md) and [F03.9 reference verification](foundation/reference-verification.md)

## How-to guides

- [Set up the Python development environment](development/setup.md)

The [experimental methodology](research/methodology.md) records the planned lab setup, experiment parameters, and instrumentation. The [F01 laboratory and metrics](product/prd.md#212-laboratory-and-metrics) section provides the earlier scenario definitions.

## Tutorials

Product tutorials are deferred until there is a working implementation. The [illustrative CLI usage](product/vision.md#illustrative-cli-usage-not-implemented) describes the planned user experience.
