#!/usr/bin/env bash
set -euo pipefail
: "${ARTIFACT_PASSWORD:?Set ARTIFACT_PASSWORD}"
[[ -s "$1" && ! -e "$2" ]]
tool=$(command -v 7zz || command -v 7z || command -v 7za)
"$tool" a -t7z -mhe=on -p"$ARTIFACT_PASSWORD" -bsp0 -mx=1 "$2" "$1"
"$tool" t -p"$ARTIFACT_PASSWORD" "$2" >/dev/null
