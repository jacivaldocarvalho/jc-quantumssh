import json
import socket
from collections.abc import Iterator
from concurrent.futures import Future, ThreadPoolExecutor
from contextlib import contextmanager

import pytest

from jc_quantumssh.application.remote import Target, discover_remote
from jc_quantumssh.cli import app
from jc_quantumssh.infrastructure.catalog import CatalogError, load_catalog
from jc_quantumssh.infrastructure.openssh.advertisement import PublicSSHAdvertisement

_BANNER = b"SSH-2.0-OpenSSH_fixture private-comment\r\n"
_VALID_LISTS = (
    b"curve25519-sha256@libssh.org,ext-info-s,kex-strict-s-v00@openssh.com",
    b"ssh-ed25519",
    b"aes128-ctr",
    b"aes256-ctr",
    b"hmac-sha2-256",
    b"hmac-sha2-512",
    b"none",
    b"zlib@openssh.com",
    b"",
    b"",
)


def _payload(lists: tuple[bytes, ...] = _VALID_LISTS) -> bytes:
    return (
        b"\x14"
        + bytes(16)
        + b"".join(len(value).to_bytes(4) + value for value in lists)
        + b"\x01"
        + bytes(4)
    )


def _packet(payload: bytes) -> bytes:
    pad = 4 + (-(5 + len(payload) + 4)) % 8
    return (1 + len(payload) + pad).to_bytes(4) + bytes([pad]) + payload + bytes(pad)


@contextmanager
def _peer(banner: bytes, response: bytes | None) -> Iterator[tuple[int, Future[bytes]]]:
    with socket.socket() as listener, ThreadPoolExecutor(max_workers=1) as executor:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        listener.settimeout(2)

        def serve() -> bytes:
            client, _ = listener.accept()
            with client:
                client.settimeout(2)
                client.sendall(banner)
                received = bytearray()
                if response is not None:
                    while not received.endswith(b"\n"):
                        part = client.recv(256)
                        if not part:
                            return bytes(received)
                        received.extend(part)
                    client.sendall(response)
                while part := client.recv(256):
                    received.extend(part)
                return bytes(received)

        yield listener.getsockname()[1], executor.submit(serve)


def test_authorized_fixture_returns_e1_and_sends_only_identification(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with _peer(b"pre-banner notice\r\n" + _BANNER, _packet(_payload())) as (port, seen):
        assert (
            app.main(
                [
                    "discover",
                    "127.0.0.1",
                    "--authorized",
                    "--port",
                    str(port),
                    "--format",
                    "json",
                ]
            )
            == 0
        )
        assert seen.result() == b"SSH-2.0-JCQuantumSSH_Discovery\r\n"
    result = json.loads(capsys.readouterr().out)
    assert result["banner"] == "SSH-2.0-OpenSSH_fixture"
    assert result["protocol_version"] == "2.0"
    assert result["evidence_level"] == "E1" and result["negotiated"] is None
    assert (
        result["host_identity_verified"] is False
        and result["user_authentication"] is None
    )
    advertised = result["advertised"]
    assert advertised["kex"][0]["classification"]["name"] == "curve25519-sha256"
    assert advertised["kex"][1]["protocol_marker"] is True
    assert advertised["mac_server_to_client"][0]["identifier"] == "hmac-sha2-512"
    assert advertised["cipher_client_to_server"][0]["identifier"] == "aes128-ctr"


@pytest.mark.parametrize("banner", [b"SSH-1.99-fixture\n", _BANNER])
def test_terminal_output_and_legacy_compatibility(
    capsys: pytest.CaptureFixture[str], banner: bytes
) -> None:
    lists = (b"unrecognized@test.invalid", *_VALID_LISTS[1:])
    with _peer(banner, _packet(_payload(lists))) as (port, _):
        assert (
            app.main(["discover", "127.0.0.1", "--authorized", "--port", str(port)])
            == 0
        )
    output = capsys.readouterr().out
    assert "E1: Unauthenticated" in output
    assert "kex: unrecognized@test.invalid" in output


@pytest.mark.parametrize(
    ("banner", "expected"),
    [
        (b"SSH-invalid\r\n", "invalid_identification"),
        (b"SSH-2.0-test-client\r\n", "invalid_identification"),
        (b"SSH-2.0-v\n", "invalid_identification"),
        (b"SSH-1.5-fixture\r\n", "unsupported_protocol_version"),
        (b"SSH-2.0-" + b"x" * 255 + b"\r\n", "identification_limit"),
        (b"x" * 4351, "identification_limit"),
        ((b"x" * 300 + b"\r\n") * 14, "identification_limit"),
    ],
)
def test_identification_rejections(banner: bytes, expected: str) -> None:
    with _peer(banner, None) as (port, seen):
        result = PublicSSHAdvertisement().probe(Target("127.0.0.1", port, 1.0, 1))
        assert seen.result() == b""
    assert result.attempt.tcp_connected and result.attempt.limitation == expected
    assert result.proposals is None


@pytest.mark.parametrize(
    ("response", "expected"),
    [
        ((35001).to_bytes(4), "packet_limit"),
        ((8).to_bytes(4), "invalid_packet_length"),
        (b"\x00\x00\x00\x0c" + b"\x00" * 12, "invalid_padding"),
        (_packet(b"\x02"), "unexpected_message"),
        (_packet(b"\x14"), "invalid_kexinit"),
        (_packet(b"\x14" + bytes(16) + b"\xff" * 4 + bytes(5)), "invalid_kexinit"),
        (_packet(_payload()[:-1] + b"\xff"), "invalid_kexinit"),
        (_packet(_payload((b"", *_VALID_LISTS[1:]))), "invalid_name_list"),
        (_packet(_payload((b"ok,,bad", *_VALID_LISTS[1:]))), "invalid_name_list"),
        (_packet(_payload((b"a," * 256 + b"a", *_VALID_LISTS[1:]))), "proposal_limit"),
        (_packet(b"\x14" + b"a" * 32768), "packet_limit"),
    ],
)
def test_malformed_proposal_returns_partial_banner(
    response: bytes, expected: str
) -> None:
    with _peer(_BANNER, response) as (port, seen):
        target = Target("127.0.0.1", port, 1.0, 3)
        result = discover_remote(
            PublicSSHAdvertisement(), target, load_catalog(), authorized=True
        )
        assert seen.result() == b"SSH-2.0-JCQuantumSSH_Discovery\r\n"
    assert result.banner == "SSH-2.0-OpenSSH_fixture"
    assert result.exit_code == 9 and result.advertised is None
    assert result.evidence_level is None
    assert len(result.attempts) == 1 and result.attempts[0].limitation == expected


def test_timeout_after_connect() -> None:
    with _peer(_BANNER, None) as (port, seen):
        result = PublicSSHAdvertisement().probe(Target("127.0.0.1", port, 0.1, 1))
        assert seen.result() == b"SSH-2.0-JCQuantumSSH_Discovery\r\n"
    assert result.attempt.limitation == "timeout" and result.protocol_version == "2.0"


def test_eof_before_proposals() -> None:
    with socket.socket() as listener, ThreadPoolExecutor(max_workers=1) as executor:
        listener.bind(("127.0.0.1", 0))
        listener.listen()
        listener.settimeout(2)

        def close_peer() -> None:
            sock, _ = listener.accept()
            sock.close()

        closing = executor.submit(close_peer)
        result = PublicSSHAdvertisement().probe(
            Target("127.0.0.1", listener.getsockname()[1], 1, 1)
        )
        closing.result()
    assert result.attempt.limitation == "unexpected_eof"


def test_refused_connection_retries_and_reports_failure(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with socket.socket() as bound:
        bound.bind(("127.0.0.1", 0))
        assert (
            app.main(
                [
                    "discover",
                    "127.0.0.1",
                    "--authorized",
                    "--port",
                    str(bound.getsockname()[1]),
                    "--attempts",
                    "2",
                ]
            )
            == 5
        )
    output = capsys.readouterr().out
    assert "TCP connected: no" in output
    assert output.count("connection_refused") == 2


@pytest.mark.parametrize(
    "args",
    [
        ["127.0.0.1"],
        ["example.invalid", "--authorized"],
        ["::ffff:127.0.0.1", "--authorized"],
        ["224.0.0.1", "--authorized"],
        ["0.0.0.0", "--authorized"],
        ["255.255.255.255", "--authorized"],
        ["fe80::1%lo", "--authorized"],
        ["127.0.0.1/24", "--authorized"],
        ["127.0.0.1", "--authorized", "--port", "65536"],
        ["127.0.0.1", "--authorized", "--attempts", "4"],
        ["127.0.0.1", "--authorized", "--timeout", "inf"],
    ],
)
def test_invalid_or_unauthorized_input_precedes_network(
    monkeypatch: pytest.MonkeyPatch, args: list[str]
) -> None:
    def unexpected_network() -> None:
        pytest.fail("Invalid input attempted discovery")

    monkeypatch.setattr(app, "PublicSSHAdvertisement", unexpected_network)
    with pytest.raises(SystemExit) as exit_info:
        app.main(["discover", *args])
    assert exit_info.value.code == 2


def test_ipv6_normalization_and_application_authorization() -> None:
    target = Target("2001:0db8:0::1", 2222, 2, 1)
    assert target.address == "2001:db8::1"
    with pytest.raises(ValueError, match="authorization"):
        discover_remote(
            PublicSSHAdvertisement(), target, load_catalog(), authorized=False
        )


@pytest.mark.parametrize("output_format", ["json", "text"])
def test_invalid_catalog_stops_remote_discovery(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    output_format: str,
) -> None:
    def invalid_catalog() -> None:
        raise CatalogError("invalid_catalog_json")

    def unexpected_network() -> None:
        pytest.fail("Invalid catalog attempted discovery")

    monkeypatch.setattr(app, "load_catalog", invalid_catalog)
    monkeypatch.setattr(app, "PublicSSHAdvertisement", unexpected_network)
    assert (
        app.main(["discover", "127.0.0.1", "--authorized", "--format", output_format])
        == 2
    )
    assert "invalid_catalog_json" in capsys.readouterr().out
