# JC QuantumSSH

JC QuantumSSH is a Python project for assessing SSH cryptographic readiness and applying policy through OpenSSH. The current foundation consists of the package skeleton, development quality gates, and an isolated OpenSSH laboratory.

## Development

Use Python 3.12 or later, uv, and GNU Make.

```sh
make sync
make check
make install-check
```

See the [development guide](docs/development/setup.md) for prerequisites and checks, or the [laboratory guide](labs/README.md) to run the isolated SSH profiles.

## Project records

- [Documentation index](docs/README.md)
- [Foundation technical acceptance](docs/foundation/acceptance.md)
- [Laboratory and validation diagrams](docs/foundation/diagrams.md)
- [Roadmap](docs/roadmap/roadmap.md) and [traceability](docs/roadmap/traceability.md)
- [Changelog](CHANGELOG.md)

The project is licensed under [Apache License 2.0](LICENSE).
