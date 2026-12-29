#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/../overlay"
conf=etc/systemd/system/qbootctl.service.d/50-sheng.conf
grep -Fxq 'ExecStartPre=/usr/bin/udevadm wait --settle --timeout=15 /dev/disk/by-partlabel/boot_a /dev/disk/by-partlabel/boot_b' "$conf"
grep -Fxq 'ExecStartPost=/usr/local/libexec/sheng-verify-slot' "$conf"
if grep -q '^ExecStart=' "$conf"; then exit 1; fi
tmp=$(mktemp -d)
trap 'rm -f "$tmp/check" "$tmp/mock"; rmdir "$tmp"' EXIT
sed 's|/usr/bin/qbootctl|./mock|g' usr/local/libexec/sheng-verify-slot > "$tmp/check"
cd "$tmp"
cat >mock <<'EOF'
#!/bin/sh
case "$*" in
    -c) echo "Current slot: $SLOT" ;;
    "-n a"|"-n b") printf '%s\n' "$ANSWER"; exit "$RC" ;;
    *) exit 99 ;;
esac
EOF
chmod +x mock
check() {
    local status=0
    SLOT="$1" ANSWER="$2" RC="$3" sh check >/dev/null 2>&1 || status=$?
    test "$status" = "$4"
}
check _a 'SLOT _a: is marked successful' 0 0
check _b 'SLOT _b: is marked successful' 0 0
check _a 'SLOT _a: is not marked successful' 0 1
check _b 'SLOT _a: is marked successful' 0 1
check N/A 'SLOT _a: is marked successful' 0 1
check _a 'SLOT _a: is marked successful' 2 2
echo 'Six simulated slot checks passed'
