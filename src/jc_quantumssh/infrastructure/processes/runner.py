"""Local process adapter with bounded stdout, stderr, and execution time."""

import os
import selectors

# The adapter invokes fixed binaries with structured arguments and no shell.
import subprocess  # nosec B404
from pathlib import Path
from time import monotonic

from jc_quantumssh.application.ports.process import ProcessFailure, ProcessResult


class BoundedProcessRunner:
    def __init__(self, timeout: float = 2.0, output_limit: int = 64 * 1024) -> None:
        self.timeout = timeout
        self.output_limit = output_limit

    def run(self, executable: Path, arguments: tuple[str, ...]) -> ProcessResult:
        return self._run(executable, arguments, check=True)

    def run_with_status(
        self, executable: Path, arguments: tuple[str, ...]
    ) -> ProcessResult:
        return self._run(executable, arguments, check=False)

    def _run(
        self, executable: Path, arguments: tuple[str, ...], *, check: bool
    ) -> ProcessResult:
        deadline = monotonic() + self.timeout
        try:
            # The OpenSSH adapter supplies the trusted path and fixed arguments.
            with subprocess.Popen(  # nosec B603
                (str(executable), *arguments),
                shell=False,
                stdin=subprocess.DEVNULL,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                cwd="/",
                env={"LANG": "C", "LC_ALL": "C", "SSH_ASKPASS_REQUIRE": "never"},
            ) as process:
                try:
                    if process.stdout is None or process.stderr is None:
                        raise ProcessFailure("process_error")
                    with selectors.DefaultSelector() as selector:
                        selector.register(
                            process.stdout, selectors.EVENT_READ, "stdout"
                        )
                        selector.register(
                            process.stderr, selectors.EVENT_READ, "stderr"
                        )
                        output = self._read(selector, deadline)
                    exit_code = process.wait(timeout=max(0.0, deadline - monotonic()))
                    if check and exit_code != 0:
                        raise ProcessFailure("nonzero_exit")
                except (
                    ProcessFailure,
                    subprocess.TimeoutExpired,
                    OSError,
                    KeyboardInterrupt,
                ):
                    process.kill()
                    raise
        except subprocess.TimeoutExpired as error:
            raise ProcessFailure("timeout") from error
        except OSError as error:
            raise ProcessFailure("process_error") from error

        try:
            return ProcessResult(
                output["stdout"].decode(), output["stderr"].decode(), exit_code
            )
        except UnicodeDecodeError as error:
            raise ProcessFailure("invalid_output") from error

    def _read(
        self, selector: selectors.BaseSelector, deadline: float
    ) -> dict[str, bytearray]:
        output = {"stdout": bytearray(), "stderr": bytearray()}
        remaining = self.output_limit
        while selector.get_map():
            timeout = deadline - monotonic()
            if timeout <= 0 or not (events := selector.select(timeout)):
                raise ProcessFailure("timeout")
            for key, _ in events:
                chunk = os.read(key.fd, min(4096, remaining + 1))
                if not chunk:
                    selector.unregister(key.fileobj)
                    continue
                remaining -= len(chunk)
                if remaining < 0:
                    raise ProcessFailure("output_limit")
                output[key.data].extend(chunk)
        return output
