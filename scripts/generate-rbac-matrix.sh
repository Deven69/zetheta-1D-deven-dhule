#!/usr/bin/env bash
set -euo pipefail

script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
script_path="$script_dir/generate-rbac-matrix.py"
python_command="${PYTHON:-python}"

if command -v python.exe >/dev/null 2>&1; then
  if command -v wslpath >/dev/null 2>&1; then
    script_path="$(wslpath -w "$script_path")"
    python_command="python.exe"
  elif command -v cygpath >/dev/null 2>&1; then
    script_path="$(cygpath -w "$script_path")"
    python_command="python.exe"
  fi
fi

if ! "$python_command" -c 'import yaml' >/dev/null 2>&1; then
  printf 'PyYAML is required for RBAC matrix generation. Install it with: python -m pip install PyYAML\n' >&2
  exit 1
fi

exec "$python_command" "$script_path" "$@"
