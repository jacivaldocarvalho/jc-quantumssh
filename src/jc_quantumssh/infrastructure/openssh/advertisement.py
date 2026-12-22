"""Read the public identification and first cleartext SSH KEXINIT only."""

import re
import socket
from ipaddress import IPv6Address, ip_address
from time import monotonic

from jc_quantumssh.application.remote import (
    PROPOSAL_CATEGORIES,
    Advertisement,
    Attempt,
    Target,
)

_CLIENT_IDENTIFICATION = b"SSH-2.0-JCQuantumSSH_Discovery\r\n"
_BANNER = re.compile(rb"SSH-([0-9]{1,4}\.[0-9]{1,4})-([!-~]+)(?: [ -~]*)?")
_NAME = re.compile(rb"[!-~]{1,64}")
_FIELDS = (
    *PROPOSAL_CATEGORIES,
    "language_client_to_server",
    "language_server_to_client",
)
_MAX_BANNER = 255
_MAX_PREAMBLE = 4096
_MAX_PACKET = 35000


class AdvertisementError(Exception):
    """A bounded public message could not be read or validated."""


class PublicSSHAdvertisement:
    def probe(self, target: Target) -> Advertisement:
        connected = False
        banner = protocol = None
        deadline = monotonic() + target.timeout
        family = (
            socket.AF_INET6
            if isinstance(ip_address(target.address), IPv6Address)
            else socket.AF_INET
        )
        try:
            with socket.socket(family, socket.SOCK_STREAM) as connection:
                connection.settimeout(_remaining(deadline))
                connection.connect((target.address, target.port))
                connected = True
                reader = _Reader(connection, deadline)
                banner, protocol = _identification(reader)
                if protocol not in {"2.0", "1.99"}:
                    raise AdvertisementError("unsupported_protocol_version")
                connection.settimeout(_remaining(deadline))
                connection.sendall(_CLIENT_IDENTIFICATION)
                proposals = _first_proposal(reader)
                return Advertisement(Attempt(True, None), banner, protocol, proposals)
        except (
            TimeoutError,
            ConnectionRefusedError,
            OSError,
            AdvertisementError,
        ) as error:
            if isinstance(error, AdvertisementError):
                reason = str(error)
            elif isinstance(error, TimeoutError):
                reason = "timeout"
            elif isinstance(error, ConnectionRefusedError):
                reason = "connection_refused"
            else:
                reason = "transport_error"
            return Advertisement(Attempt(connected, reason), banner, protocol)


def _remaining(deadline: float) -> float:
    remaining = deadline - monotonic()
    if remaining <= 0:
        raise TimeoutError
    return remaining


class _Reader:
    def __init__(self, connection: socket.socket, deadline: float) -> None:
        self.connection = connection
        self.deadline = deadline
        self.buffer = bytearray()

    def _receive(self, limit: int) -> None:
        self.connection.settimeout(_remaining(self.deadline))
        data = self.connection.recv(limit)
        if not data:
            raise AdvertisementError("unexpected_eof")
        self.buffer.extend(data)

    def read(self, size: int) -> bytes:
        while len(self.buffer) < size:
            self._receive(min(size - len(self.buffer), 4096))
        result = bytes(self.buffer[:size])
        del self.buffer[:size]
        return result

    def line(self, limit: int) -> bytes:
        while (end := self.buffer.find(b"\n")) < 0:
            if len(self.buffer) >= limit:
                raise AdvertisementError("identification_limit")
            self._receive(min(256, limit - len(self.buffer)))
        return self.read(end + 1)


def _identification(reader: _Reader) -> tuple[str, str]:
    remaining = _MAX_PREAMBLE + _MAX_BANNER
    while remaining >= _MAX_BANNER:
        line = reader.line(remaining)
        if line.startswith(b"SSH-"):
            if len(line) > _MAX_BANNER:
                raise AdvertisementError("identification_limit")
            # SSH 1.99 servers can omit the CR for backward compatibility.
            content = line.removesuffix(b"\n").removesuffix(b"\r")
            match = _BANNER.fullmatch(content)
            if (
                match is None
                or b"-" in match[2]
                or not line.endswith(b"\r\n")
                and match[1] != b"1.99"
            ):
                raise AdvertisementError("invalid_identification")
            protocol = match[1].decode("ascii")
            software = match[2].decode("ascii")
            return f"SSH-{protocol}-{software}", protocol
        remaining -= len(line)
    raise AdvertisementError("identification_limit")


def _first_proposal(reader: _Reader) -> dict[str, tuple[str, ...]]:
    length = int.from_bytes(reader.read(4))
    total = length + 4
    if total > _MAX_PACKET:
        raise AdvertisementError("packet_limit")
    if total < 16 or total % 8:
        raise AdvertisementError("invalid_packet_length")
    packet = reader.read(length)
    padding_length = packet[0]
    if padding_length < 4 or padding_length >= length - 1:
        raise AdvertisementError("invalid_padding")
    payload = packet[1:-padding_length]
    if len(payload) > 32768:
        raise AdvertisementError("packet_limit")
    if payload[0] != 20:
        raise AdvertisementError("unexpected_message")

    position = 17  # Message type plus opaque cookie.
    proposals: dict[str, tuple[str, ...]] = {}
    for field in _FIELDS:
        if position + 4 > len(payload) - 5:
            raise AdvertisementError("invalid_kexinit")
        size = int.from_bytes(payload[position : position + 4])
        position += 4
        if position + size > len(payload) - 5:
            raise AdvertisementError("invalid_kexinit")
        values = payload[position : position + size]
        position += size
        if field in PROPOSAL_CATEGORIES:
            proposals[field] = _names(values, required=True)
        else:
            _names(values, required=False)
    if len(payload) - position != 5 or payload[position + 1 :] != b"\x00" * 4:
        raise AdvertisementError("invalid_kexinit")
    return proposals


def _names(values: bytes, *, required: bool) -> tuple[str, ...]:
    if not values and not required:
        return ()
    names = values.split(b",")
    if len(names) > 256:
        raise AdvertisementError("proposal_limit")
    if not all(_NAME.fullmatch(name) for name in names):
        raise AdvertisementError("invalid_name_list")
    return tuple(name.decode("ascii") for name in names)
