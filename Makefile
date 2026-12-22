.PHONY: sync lint format format-check types test security audit check build install-check

UV ?= uv
RUN = $(UV) run --no-sync

sync:
	$(UV) lock --check
	$(UV) sync --frozen

lint:
	$(RUN) ruff check src tests

format:
	$(RUN) ruff format src tests

format-check:
	$(RUN) ruff format --check src tests

types:
	$(RUN) mypy

test:
	$(RUN) pytest

security:
	$(RUN) bandit -c pyproject.toml -r src

audit:
	@set -eu; \
	requirements=$$(mktemp); \
	trap 'rm -f -- "$$requirements"' EXIT; \
	$(UV) export --frozen --no-emit-project --format requirements-txt > "$$requirements"; \
	$(RUN) pip-audit --strict --require-hashes --disable-pip -r "$$requirements"

check: lint format-check types test security audit

build:
	$(UV) build --no-build-isolation --python "$$($(RUN) python -c 'import sys; print(sys.executable)')"

install-check: build
	@set -eu; \
	build_dir=$$(mktemp -d); \
	trap 'rm -rf -- "$$build_dir"' EXIT; \
	set -- dist/jc_quantumssh-*.whl; \
	test "$$#" -eq 1 && test -f "$$1"; \
	python_path=$$($(RUN) python -c 'import sys; print(sys.executable)'); \
	$(UV) venv --python "$$python_path" "$$build_dir/venv"; \
	$(UV) pip install --python "$$build_dir/venv/bin/python" --offline "$$1"; \
	$(UV) pip check --python "$$build_dir/venv/bin/python"; \
	"$$build_dir/venv/bin/python" -I -c 'import sys; from pathlib import Path; from importlib.metadata import version; import jc_quantumssh; assert Path(jc_quantumssh.__file__).is_relative_to(sys.prefix); print(version("jc-quantumssh"))'
