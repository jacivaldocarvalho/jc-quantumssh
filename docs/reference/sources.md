# References and limitations

## 6.1 Normative and technical references from the approved phases

| Reference | Scope |
|---|---|
| [NIST FIPS 203](https://csrc.nist.gov/pubs/fips/203/final) | ML-KEM |
| [NIST FIPS 204](https://csrc.nist.gov/pubs/fips/204/final) | ML-DSA |
| [NIST FIPS 205](https://csrc.nist.gov/pubs/fips/205/final) | SLH-DSA |
| [RFC 4251](https://www.rfc-editor.org/rfc/rfc4251.html) | SSH architecture |
| [RFC 4252](https://www.rfc-editor.org/rfc/rfc4252.html) | SSH authentication |
| [RFC 4253](https://www.rfc-editor.org/rfc/rfc4253.html) | SSH transport |
| [RFC 9142](https://www.rfc-editor.org/rfc/rfc9142.html) | SSH key exchange recommendations |
| [RFC 9941](https://www.rfc-editor.org/rfc/rfc9941.html) | Hybrid NTRU Prime + X25519 KEX, as recorded in F02 |
| [RFC 10042](https://www.rfc-editor.org/rfc/rfc10042.html) | Hybrid ML-KEM + ECDH KEX, as recorded in F02 |
| [OpenSSH PQC](https://www.openssh.org/pq.html) | OpenSSH post-quantum implementation |
| [OpenSSH Release Notes](https://www.openssh.org/releasenotes.html) | Version evolution and compatibility |
| [NIST SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) | Secure Software Development Framework |

References and version assumptions are reproduced from the approved requirements and architecture. This consolidation is not a fresh standards or release-note audit; validate the exact RFC identifiers, algorithm names, availability, maturity and version-specific behavior against authoritative sources before implementation or security claims.

## 6.2 Open issues and limitations

- The remote repository was reported created; the F03.1 origin check was local. A remote-state check is still pending.
- PyPI package-name availability remains to be verified.
- OpenSSH capabilities, aliases, versions, authentication modes and interoperability must be proven in the F03 laboratory.
- Experimental hybrid signatures are not treated as established production features.
- Readiness weights are experimental and need calibration. Aggregate scores do not guarantee quantum security or certification.
- Some evidence requires controlled authentication or authorized administrative data; insufficient evidence must remain explicit.
- The approved threat model and planned controls are conceptual until tested. Residual risks must be reassessed.
- The necessity of a limited public-message parser, feasibility of per-stage timing, exact schemas and implementation behavior remain to be validated in the relevant phases.
- Experimental network conditions and workload examples are synthetic. No measured performance results are asserted.
- No production security assurance, certification, implementation results, or independent audit is inferred from planning approval.
- Neither F03.2 acceptance nor later phase execution is implied by the creation of this document.
