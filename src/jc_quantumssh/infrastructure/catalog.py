"""Load and validate the catalog shipped with this distribution."""

import json
import re
from collections.abc import Collection
from dataclasses import fields
from importlib import resources
from urllib.parse import urlsplit

from jc_quantumssh.domain.crypto.catalog import CatalogEntry, CryptoCatalog

_IDENTIFIER = re.compile(r"[A-Za-z0-9][A-Za-z0-9._+@-]{0,127}")
_CATALOG_FIELDS = {field.name for field in fields(CatalogEntry)}


class CatalogError(Exception):
    """The packaged catalog could not be trusted as a complete resource."""


def _unique_object(pairs: list[tuple[str, object]]) -> dict[str, object]:
    result = dict(pairs)
    if len(result) != len(pairs):
        raise CatalogError("duplicate_catalog_field")
    return result


def load_catalog() -> CryptoCatalog:
    resource = resources.files("jc_quantumssh").joinpath("resources/catalogs/ssh.json")
    try:
        return parse_catalog(resource.read_text(encoding="utf-8"))
    except (OSError, UnicodeError) as error:
        raise CatalogError("catalog_unreadable") from error


def parse_catalog(text: str) -> CryptoCatalog:
    try:
        data = json.loads(text, object_pairs_hook=_unique_object)
    except json.JSONDecodeError as error:
        raise CatalogError("invalid_catalog_json") from error
    if not isinstance(data, dict) or set(data) != {
        "schema_version",
        "catalog_version",
        "algorithms",
    }:
        raise CatalogError("invalid_catalog_structure")
    if data["schema_version"] != "1.0":
        raise CatalogError("unsupported_catalog_schema")
    version, algorithms = data["catalog_version"], data["algorithms"]
    if not isinstance(version, str) or not re.fullmatch(
        r"[0-9]+\.[0-9]+\.[0-9]+", version
    ):
        raise CatalogError("invalid_catalog_version")
    if not isinstance(algorithms, list) or not algorithms:
        raise CatalogError("invalid_catalog_entries")
    index: dict[tuple[str, str], CatalogEntry] = {}
    for raw in algorithms:
        entry = _parse_entry(raw)
        for identifier in (entry.name, *entry.aliases):
            key = (entry.category, identifier)
            if key in index:
                raise CatalogError("duplicate_algorithm_identifier")
            index[key] = entry
    return CryptoCatalog(version, index)


def _enum(data: dict[str, object], key: str, choices: Collection[str]) -> str:
    value = data[key]
    if not isinstance(value, str) or value not in choices:
        raise CatalogError(f"invalid_catalog_{key}")
    return value


def _strings(value: object, key: str) -> tuple[str, ...]:
    if not isinstance(value, list) or not all(
        isinstance(item, str) and item.strip() and item.isprintable() for item in value
    ):
        raise CatalogError(f"invalid_catalog_{key}")
    return tuple(value)


def _parse_entry(raw: object) -> CatalogEntry:
    if not isinstance(raw, dict) or set(raw) != _CATALOG_FIELDS:
        raise CatalogError("invalid_catalog_entry")
    name = raw["name"]
    aliases = _strings(raw["aliases"], "aliases")
    if not isinstance(name, str) or not all(
        _IDENTIFIER.fullmatch(value) for value in (name, *aliases)
    ):
        raise CatalogError("invalid_algorithm_identifier")
    components = _strings(raw["components"], "components")
    if not components:
        raise CatalogError("invalid_catalog_components")
    specification = raw["specification"]
    if not isinstance(specification, str) or not specification.startswith("https://"):
        raise CatalogError("invalid_catalog_specification")
    try:
        if not specification.isascii() or not specification.isprintable():
            raise ValueError
        if not urlsplit(specification).hostname:
            raise ValueError
    except ValueError as error:
        raise CatalogError("invalid_catalog_specification") from error
    return CatalogEntry(
        name,
        _enum(raw, "category", {"key_exchange", "signature", "cipher", "integrity"}),
        _enum(raw, "family", {"classical", "hybrid", "post_quantum", "symmetric"}),
        components,
        _enum(
            raw,
            "quantum_resistance",
            {"classical", "designed_to_resist", "not_assessed"},
        ),
        specification,
        _enum(raw, "lifecycle", {"active", "legacy", "obsolete"}),
        aliases,
        _enum(raw, "implementation_status", {"established", "experimental"}),
        _strings(raw["limitations"], "limitations"),
    )
