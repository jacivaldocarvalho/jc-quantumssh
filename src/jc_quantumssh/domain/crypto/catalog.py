"""Metadata for recognized SSH algorithm identifiers."""

from dataclasses import dataclass


@dataclass(frozen=True)
class CatalogEntry:
    name: str
    category: str
    family: str
    components: tuple[str, ...]
    quantum_resistance: str
    specification: str
    lifecycle: str
    aliases: tuple[str, ...]
    implementation_status: str
    limitations: tuple[str, ...]


@dataclass(frozen=True)
class CryptoCatalog:
    version: str
    index: dict[tuple[str, str], CatalogEntry]

    def identify(self, category: str, name: str) -> CatalogEntry | None:
        return self.index.get((category, name))
