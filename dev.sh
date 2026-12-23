#!/bin/bash
set -euo pipefail

cd "$(dirname "$0")"
uv run --locked pre-commit run --all-files --hook-stage pre-push
uv run --locked pytest
uv build --no-sources
uv run --locked mkdocs serve --config-file tests/fixtures/mkdocs.plugins.yml --verbose
