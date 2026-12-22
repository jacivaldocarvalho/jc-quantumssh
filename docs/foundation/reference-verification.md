# Foundation reference verification

The F03.9 review checked publication status, scope, and identifiers against official sources. The [approved reference list](../reference/sources.md) preserves the planning baseline. Lab evidence establishes the behavior of the tested OpenSSH build.

| Reference | Verified scope and status |
| --- | --- |
| [RFC 4251](https://www.rfc-editor.org/info/rfc4251), [RFC 4252](https://www.rfc-editor.org/info/rfc4252), [RFC 4253](https://www.rfc-editor.org/info/rfc4253) | Standards Track specifications for SSH architecture, user authentication, and transport respectively. |
| [RFC 9142](https://www.rfc-editor.org/info/rfc9142) | Standards Track update to SSH KEX recommendations and RFC 4253. |
| [RFC 9941](https://www.rfc-editor.org/info/rfc9941) | Informational IETF RFC for `sntrup761x25519-sha512`, the hybrid NTRU Prime and X25519 KEX exercised in the lab. |
| [RFC 10042](https://www.rfc-editor.org/info/rfc10042) | Informational IETF RFC for SSH hybrid ML-KEM KEX, including the `mlkem768x25519-sha256` identifier exercised in the lab. |
| [FIPS 203](https://csrc.nist.gov/pubs/fips/203/final), [FIPS 204](https://csrc.nist.gov/pubs/fips/204/final), [FIPS 205](https://csrc.nist.gov/pubs/fips/205/final) | Final NIST standards for ML-KEM, ML-DSA, and SLH-DSA respectively. These publications define primitives. |
| [NIST SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final) | Final SSDF version 1.1 guidance for secure software development practices. |

The [OpenSSH PQC guidance](https://www.openssh.org/pq.html) describes hybrid key agreement. The [upstream release notes](https://www.openssh.org/releasenotes.html) date experimental ML-DSA-44 plus Ed25519 composite signatures to OpenSSH 10.4 and the unqualified `ssh-mldsa44-ed25519` identifier to 10.6. The F02 reference to 10.6 as experimental is imprecise. Neither upstream milestone changes the result for the pinned lab build, which rejected the signature requirements for both host and user. [F03.5 negotiation evidence](../../labs/f03.5-evidence.md) and [F03.6 authentication evidence](../../labs/f03.6-evidence.md) record the verified capabilities.

This review supports documentation accuracy. Product-level conformance and deployment assurance remain unevaluated.
