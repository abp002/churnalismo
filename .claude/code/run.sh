#!/usr/bin/env bash
# Contrato de verificación (plugin code). Verbo no implementado: sale 0.
set -euo pipefail
cd "$(dirname "$0")/../.."
case "${1:-}" in
  test|rapido|humo) uv run pytest -q ;;
  *) exit 0 ;;
esac
