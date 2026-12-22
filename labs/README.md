# Isolated OpenSSH laboratory

This lab provisions the three F03.4 server profiles and a client. All services use the same Debian image, pinned by digest, and OpenSSH packages pinned to `1:10.0p1-7+deb13u4`.

| Service | Configured key exchange |
| --- | --- |
| `classical` | `curve25519-sha256` |
| `hybrid-ntru` | `sntrup761x25519-sha512` |
| `hybrid-mlkem` | `mlkem768x25519-sha256` |

Each server enables a single KEX algorithm and uses disposable Ed25519 host and client keys. The server accepts public-key authentication with forwarding, PTYs, and arbitrary session commands disabled. The client configuration pins the generated host public keys and uses strict host-key checking.

## Build and start

Use Linux Docker Engine 28 or later, with support for the isolated bridge gateway mode, and Docker Compose with `up --wait` support. Run these commands from the repository root.

```sh
docker compose -f labs/compose.yaml config --quiet
docker compose -f labs/compose.yaml build keys
docker compose -f labs/compose.yaml up --no-build --wait --wait-timeout 60
docker compose -f labs/compose.yaml ps --all
```

The networkless key initializer exits after provisioning four project-scoped volumes. The client and servers mount only their own volumes, read-only. The servers and the non-root client share a single internal bridge with IPv4 gateway mode set to `isolated` and IPv6 disabled. SSH listens on container port 2222 without host port mappings. All containers use read-only root filesystems and `no-new-privileges`. The initializer receives only `CHOWN`; servers receive only `SETUID`, `SETGID`, and `SYS_CHROOT` for OpenSSH privilege separation.

## Check readiness

```sh
docker compose -f labs/compose.yaml exec -T client ssh -V
docker compose -f labs/compose.yaml exec -T client ssh -Q kex
docker compose -f labs/compose.yaml exec -T client ssh -F /opt/lab/ssh_config -G hybrid-mlkem
```

The server health check reads the local SSH protocol banner. The client health check verifies that it can read its disposable identity and that the host-key file is populated. The `ssh -Q` and `ssh -G` commands inspect the compiled capabilities and effective configuration. These checks establish readiness for the later negotiation phase.

## Stop and discard disposable keys

```sh
docker compose -f labs/compose.yaml down --volumes
```

Use the same Compose project name for startup and shutdown. The volumes survive a stop or a shutdown without `--volumes`. To regenerate every key, remove the lab volumes and start again. Private key material is generated at runtime and stays in the project volumes.

## Limitations

- The image build needs access to Docker Hub and the signed Debian repositories. If a pinned package is no longer available, the build fails. Transitive package resolution still uses the current signed Debian indexes.
- F03.4 checks local readiness and isolation. Negotiation and authentication experiments, network emulation, and measurements belong to later phases.
