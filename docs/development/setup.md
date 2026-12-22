# Set up the Python development environment

Use Python 3.12 or later, uv, and GNU Make on Linux. The default interpreter is Python 3.12, and CI uses uv 0.14.0.

```bash
make sync
make check
make install-check
```

- `make sync` verifies that `uv.lock` matches `pyproject.toml` and synchronizes the project environment from the frozen lockfile.
- `make check` runs Ruff lint and format checks, Mypy, pytest with a 90% coverage threshold, Bandit, and pip-audit. The audit checks the locked dependencies for the active Python environment against PyPI's advisory service and requires network access.
- `make install-check` builds the source distribution and wheel, installs the wheel offline in a fresh virtual environment, checks its dependencies, and imports the installed package.

Run `make format` to apply Ruff formatting. The package currently provides only the Python packaging foundation.
