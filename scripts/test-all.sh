#!/usr/bin/env bash
# TDD/quality gate: roda toda a pirâmide de testes + lint + format + type-check.
# Chamado pelo .git/hooks/pre-push.
set -euo pipefail

REPO_ROOT="$(git rev-parse --show-toplevel)"
cd "$REPO_ROOT"

uv run pytest
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests
