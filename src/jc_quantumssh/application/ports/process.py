"""Port for bounded local process execution."""

from dataclasses import dataclass
from pathlib import Path
from typing import Protocol


@dataclass(frozen=True)
class ProcessResult:
    stdout: str
    stderr: str
    exit_code: int = 0


class ProcessFailure(Exception):
    """A diagnostic process failed with a safe, machine-readable reason."""


class ProcessRunner(Protocol):
    def run(self, executable: Path, arguments: tuple[str, ...]) -> ProcessResult: ...


class ObservedProcessRunner(Protocol):
    def run_with_status(
        self, executable: Path, arguments: tuple[str, ...]
    ) -> ProcessResult: ...
