#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../.."
COMMIT=cbb5c8189d280419def6b96bc1f781e0d24b77ff
REMENDO=../adaptador/pyanns/alteracao_AVX-512.diff

git submodule update --init pyanns
atual=$(git -C pyanns rev-parse HEAD)
if [ "$atual" != "$COMMIT" ]; then
  echo "pyanns/ está em $atual, esperado $COMMIT. Rode: git -C pyanns checkout $COMMIT" >&2
  exit 1
fi

if git -C pyanns apply --reverse --check "$REMENDO" 2>/dev/null; then
  echo "remendo já aplicado"
else
  git -C pyanns apply "$REMENDO"
  echo "remendo aplicado"
fi

# Sem isolamento de build (pyproject.toml), o pyanns só compila depois que numpy, pybind11 e setuptools estão no ambiente.
uv sync --no-install-package seismic --no-install-package pyanns --group pyanns
uv sync --no-install-package seismic --group pyanns
uv run --no-sync python -c "import pyanns; from pyanns import SparseHNSWIndex; print('pyanns instalado:', pyanns.__file__)"
