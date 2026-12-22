# Cryptographic policy

## 3.6 Cryptographic foundation and compatibility

The approved baseline refers to RFC 4251, RFC 4252, RFC 4253, RFC 9142, RFC 9941 (hybrid NTRU Prime and X25519), RFC 10042 (hybrid ML-KEM and ECDH, described in F02 as an August 2026 informational specification of three SSH hybrid KEX mechanisms), FIPS 203 (ML-KEM), FIPS 204 (ML-DSA), FIPS 205 (SLH-DSA), and NIST SP 800-218. See [Section 6](../reference/sources.md#references-and-limitations) for links and validation limitations.

### Initial catalog

| Algorithm | Category | Baseline classification |
|---|---|---|
| `mlkem768x25519-sha256` | KEX | Hybrid PQC |
| `mlkem768nistp256-sha256` | KEX | Hybrid PQC |
| `mlkem1024nistp384-sha384` | KEX | Hybrid PQC |
| `sntrup761x25519-sha512` | KEX | Hybrid PQC |
| `curve25519-sha256` | KEX | Classical |
| `ecdh-sha2-nistp256` | KEX | Classical |
| `ssh-ed25519` | Signature | Classical |
| `rsa-sha2-512` | Signature | Classical |
| `ssh-mldsa44-ed25519` | Signature | Experimental hybrid PQC |
| `aes256-gcm@openssh.com` | Cipher | Symmetric |
| `chacha20-poly1305@openssh.com` | Cipher | Symmetric |
| `ssh-dss` | Signature | Obsolete |

An algorithm in the catalog is not necessarily available in all OpenSSH releases. Catalog identifiers and aliases must be verified against normative specifications and the implementation.

### OpenSSH version assumptions from the approved F02

| Version | Capability recorded in the baseline |
|---|---|
| 9.0 | Hybrid NTRU Prime key exchange by default |
| 9.9 | Introduction of hybrid ML-KEM |
| 10.0 | Hybrid ML-KEM as default preference |
| 10.1 | Warnings about non-PQC key exchanges |
| 10.6 | Experimental hybrid ML-DSA + Ed25519 signatures |

Experimental hybrid signatures are described as not enabled by default, requiring explicit configuration and compatibility validation. These are retained implementation/version claims from F02, not verified local results.

Discovery considers installed versions and possible backports, available client algorithms, effective configuration, advertised server algorithms, actual negotiation, authentication and identity evidence, and standardization/stability. Version numbers alone do not determine capabilities. Experimental support remains distinct from established support.

## 3.10 Policy engine and enforcement

| Component | Responsibility |
|---|---|
| Policy Evaluation | Evaluate evidence and produce compliance results |
| Policy Enforcement | Apply restrictions to the actual connection |

```mermaid
flowchart TD
    A[Policy YAML] --> B[Schema Validation]
    B --> C[Semantic Validation]
    C --> D[Normalized Policy]
    D --> E[Policy Evaluator]
    D --> F[OpenSSH Argument Builder]
    G[Collected Evidence] --> E
    E --> H[Compliance Result]
    F --> I[Restricted OpenSSH Process]
    I --> J[Negotiation and Authentication]
```

The five profiles defined in [Section 2.8](../product/prd.md#28-declarative-policies) are preserved. The `pqc-strict` profile may be unavailable in particular SSH versions or implementations; in that case, fail explicitly.

Policy precedence, from highest to lowest:

1. Mandatory product security controls.
2. Restrictions of the selected policy.
3. Authorized operator configuration.
4. Operational preferences.
5. Product defaults.

Lower-precedence settings cannot weaken mandatory restrictions.
