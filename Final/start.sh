#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
if [[ ! -x .venv/bin/python ]]; then
    echo "Zuerst bash install.sh im Ordner Final ausführen." >&2
    exit 1
fi
exec .venv/bin/python -u -m miss_app "$@"
