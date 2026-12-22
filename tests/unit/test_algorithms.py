import json
from importlib import resources
from pathlib import Path
from typing import Any

import pytest

from jc_quantumssh.application.algorithms import inventory_algorithms
from jc_quantumssh.application.environment import (
    EnvironmentReport,
    Limitation,
    LocalCapabilities,
)
from jc_quantumssh.cli import app
from jc_quantumssh.infrastructure import catalog


def environment(capabilities: LocalCapabilities) -> EnvironmentReport:
    return EnvironmentReport("Linux", "x86_64", "3.12.3", capabilities)


def test_observed_identifiers_and_configuration_are_independent() -> None:
    alias = "sntrup761x25519-sha512@openssh.com"
    canonical = "sntrup761x25519-sha512"
    fixture = LocalCapabilities(
        "available",
        algorithms={
            "kex": [alias, "unregistered-kex@test.invalid"],
            "key": ["ssh-rsa"],
            "sig": ["rsa-sha2-512", "ssh-mldsa44-ed25519@openssh.com"],
            "cipher": ["chacha20-poly1305@openssh.com"],
        },
        effective_config={
            "kexalgorithms": canonical,
            "hostkeyalgorithms": "ssh-rsa,rsa-sha2-512",
            "pubkeyacceptedalgorithms": "ssh-ed25519",
            "ciphers": "chacha20-poly1305@openssh.com",
            "macs": "hmac-sha2-256-etm@openssh.com",
        },
        limitations=(Limitation("mac", "timeout"),),
    )
    report = inventory_algorithms(environment(fixture), catalog.load_catalog())
    rows = {entry.identifier: entry for entry in report.algorithms}
    assert report.exit_code == 9
    assert report.remote_evidence == {
        "advertised": None,
        "negotiated": None,
        "authentication": None,
    }
    assert report.local_key_formats == ["ssh-rsa"]
    assert rows[alias].classification is rows[canonical].classification
    assert rows[alias].local_supported is True
    assert rows[alias].effective_configuration == {"kexalgorithms": False}
    assert rows[canonical].local_supported is False
    assert rows[canonical].effective_configuration == {"kexalgorithms": True}
    assert rows["unregistered-kex@test.invalid"].classification is None
    assert rows["ssh-rsa"].local_supported is False
    assert rows["ssh-rsa"].effective_configuration == {
        "hostkeyalgorithms": True,
        "pubkeyacceptedalgorithms": False,
    }
    assert rows["ssh-ed25519"].effective_configuration == {
        "hostkeyalgorithms": False,
        "pubkeyacceptedalgorithms": True,
    }
    experimental = rows["ssh-mldsa44-ed25519@openssh.com"].classification
    assert (
        experimental is not None
        and experimental.implementation_status == "experimental"
    )
    assert experimental.name == "ssh-mldsa44-ed25519@openssh.com"
    assert rows["chacha20-poly1305@openssh.com"].category == "cipher"
    mac = rows["hmac-sha2-256-etm@openssh.com"]
    assert mac.category == "integrity" and mac.local_supported is None
    assert mac.effective_configuration == {"macs": True}


def test_failed_configuration_does_not_imply_disabled_algorithms() -> None:
    fixture = LocalCapabilities(
        "available",
        algorithms={"kex": ["curve25519-sha256"]},
        limitations=(Limitation("effective_config", "timeout"),),
    )
    report = inventory_algorithms(environment(fixture), catalog.load_catalog())
    assert report.exit_code == 9 and report.local_key_formats is None
    assert report.algorithms[0].effective_configuration == {"kexalgorithms": None}


def test_catalog_uses_exact_category_and_preserves_distinct_signatures() -> None:
    resource = catalog.load_catalog()
    legacy = resource.identify("signature", "ssh-mldsa44-ed25519@openssh.com")
    current = resource.identify("signature", "ssh-mldsa44-ed25519")
    assert legacy is not None and current is not None and legacy != current
    assert legacy.lifecycle == "legacy" and current.lifecycle == "active"
    assert resource.identify("signature", "curve25519-sha256") is None
    classical = resource.identify("key_exchange", "curve25519-sha256@libssh.org")
    assert classical is not None
    assert (classical.family, classical.name) == ("classical", "curve25519-sha256")
    for identifier in ("aes256-gcm@openssh.com", "chacha20-poly1305@openssh.com"):
        cipher = resource.identify("cipher", identifier)
        assert cipher is not None and cipher.family == "symmetric"
        assert resource.identify("integrity", identifier) is None


@pytest.fixture
def catalog_document() -> dict[str, Any]:
    resource = resources.files("jc_quantumssh").joinpath("resources/catalogs/ssh.json")
    result: dict[str, Any] = json.loads(resource.read_text())
    return result


@pytest.mark.parametrize(
    ("key", "value", "reason"),
    [
        ("schema_version", "2.0", "unsupported_catalog_schema"),
        ("catalog_version", "1.dev", "invalid_catalog_version"),
        ("algorithms", [], "invalid_catalog_entries"),
    ],
)
def test_invalid_catalog_metadata(
    catalog_document: dict[str, Any], key: str, value: object, reason: str
) -> None:
    catalog_document[key] = value
    with pytest.raises(catalog.CatalogError, match=f"^{reason}$"):
        catalog.parse_catalog(json.dumps(catalog_document))


@pytest.mark.parametrize(
    ("key", "value", "reason"),
    [
        ("unexpected_field", True, "invalid_catalog_entry"),
        ("name", "bad identifier", "invalid_algorithm_identifier"),
        ("aliases", [None], "invalid_catalog_aliases"),
        ("category", "misc", "invalid_catalog_category"),
        ("family", None, "invalid_catalog_family"),
        ("components", [], "invalid_catalog_components"),
        ("specification", "file:///secret", "invalid_catalog_specification"),
        ("specification", "https://", "invalid_catalog_specification"),
        ("specification", "https://example.org/\x1b", "invalid_catalog_specification"),
    ],
)
def test_invalid_catalog_entry(
    catalog_document: dict[str, Any], key: str, value: object, reason: str
) -> None:
    entry = catalog_document["algorithms"][0]
    entry[key] = value
    with pytest.raises(catalog.CatalogError, match=f"^{reason}$"):
        catalog.parse_catalog(json.dumps(catalog_document))


def test_alias_collision(catalog_document: dict[str, Any]) -> None:
    first, second, *_ = catalog_document["algorithms"]
    first["aliases"].append(second["name"])
    with pytest.raises(catalog.CatalogError, match="duplicate_algorithm_identifier"):
        catalog.parse_catalog(json.dumps(catalog_document))


@pytest.mark.parametrize(
    ("text", "reason"),
    [
        ("{", "invalid_catalog_json"),
        ("[]", "invalid_catalog_structure"),
        (
            '{"schema_version": "1.0", "schema_version": "2.0"}',
            "duplicate_catalog_field",
        ),
    ],
)
def test_malformed_catalog_document(text: str, reason: str) -> None:
    with pytest.raises(catalog.CatalogError, match=f"^{reason}$"):
        catalog.parse_catalog(text)


def test_missing_catalog_is_reported_without_probing(
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    tmp_path: Path,
) -> None:
    def must_not_discover() -> EnvironmentReport:
        pytest.fail("OpenSSH discovery ran with an invalid catalog")

    monkeypatch.setattr(resources, "files", lambda _package: tmp_path)
    monkeypatch.setattr(app, "_discover", must_not_discover)
    assert app.main(["algorithms", "--format", "json"]) == 2
    report = json.loads(capsys.readouterr().out)
    assert report["catalog_version"] is None and report["algorithms"] == []
    assert report["limitations"] == [
        {"check": "catalog", "reason": "catalog_unreadable"}
    ]


def test_missing_openssh_returns_dependency_status(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    report = environment(
        LocalCapabilities(
            "missing", limitations=(Limitation("openssh", "executable_missing"),)
        )
    )
    monkeypatch.setattr(app, "_discover", lambda: report)
    assert app.main(["algorithms", "--format", "json"]) == 4
    result = json.loads(capsys.readouterr().out)
    assert result["catalog_version"] == "1.0.0"
    assert result["algorithms"] == [] and result["exit_code"] == 4


def test_terminal_classifies_aliases_and_unknowns(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    report = environment(
        LocalCapabilities(
            "available",
            version="9.6p1",
            algorithms={
                "key": ["ssh-ed25519"],
                "kex": ["curve25519-sha256@libssh.org", "future"],
            },
            limitations=(Limitation("effective_config", "timeout"),),
        )
    )
    monkeypatch.setattr(app, "_discover", lambda: report)
    assert app.main(["algorithms"]) == 9
    output = capsys.readouterr().out
    assert "alias of curve25519-sha256" in output
    assert "future [unknown] local=yes" in output
    assert "kexalgorithms=unknown" in output
    assert "Local key formats: ssh-ed25519" in output
    assert "not collected" in output
    assert "Limitation: effective_config (timeout)" in output
