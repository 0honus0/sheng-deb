#!/bin/bash
# Run in the unpacked Debian source after its quilt patches have been applied.
set -eu
fix="$(dirname "$0")/touch-leave.patch"
if patch -p1 --dry-run -R -f --fuzz=0 < "$fix" >/dev/null; then
    exit 10
fi
patch -p1 -f --fuzz=0 < "$fix"
