# JC QuantumSSH

## Scope and routing

- Follow the approved phase and its deliverables. Stop at the phase boundary, report evidence and open items, and wait for explicit approval before starting the next phase.
- Work directly by default. Use the [specialist directory](.agquantumssh/README.md) to select the smallest set of profiles needed for the task. Apply their guidance locally and delegate only when explicitly authorized.
- Give each specialist the relevant context, a bounded question, and the expected evidence. Reuse verified findings, read targeted excerpts, and summarize results to conserve tokens.

## Engineering rules

- Design CLI-first. Keep commands scriptable, with stable exit codes and clear diagnostics.
- Use OpenSSH as the SSH engine. Use established implementations for cryptography. Custom cryptographic primitives, protocols, and implementations are prohibited.
- Fail closed when required security policy cannot be verified or enforced. Report the cause and require an explicit policy decision before any relaxation.
- Keep documentation under version control using Docs as Code. Update affected usage, security assumptions, and operational guidance with the change.

See the [documentation index](docs/README.md) for the approved planning baseline and traceability.

## Validation and handoff

- Match validation to the phase. For behavior changes, run relevant tests through the CLI and cover expected failures and security-policy enforcement. For documentation-only phases, check references, consistency, and whitespace.
- Record commands, relevant results, environment assumptions, and any checks that could not run. Redact secrets and distinguish verified results from assumptions.
- Report completed deliverables, limitations, and pending items for approval.
