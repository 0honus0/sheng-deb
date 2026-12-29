#!/usr/bin/env bash
# Stage a matching Image and DTB from a trusted sheng kernel package.
set -euo pipefail

fail() { printf 'export-esp: %s\n' "$*" >&2; exit 1; }
[[ $# == 2 && -n $2 ]] || fail "usage: $0 linux-xiaomi-sheng.deb NEW_DIRECTORY"
pkg=$(realpath -e -- "$1")
out=${2%/}
[[ -n $out && ! -e $out && ! -L $out ]] || fail "output already exists: $out"
command -v fdtget >/dev/null || fail 'install device-tree-compiler'
[[ $(dpkg-deb -f "$pkg" Package) == linux-xiaomi-sheng ]] || fail 'wrong package'
[[ $(dpkg-deb -f "$pkg" Architecture) == arm64 ]] || fail 'expected arm64'
version=$(dpkg-deb -f "$pkg" Version)
[[ $version =~ ^[0-9][a-zA-Z0-9.+:~-]*$ ]] || fail 'invalid kernel version'

work=$(mktemp -d -- "$(dirname -- "$out")/.sheng-esp.XXXXXXXX")
trap 'rm -rf -- "$work"' EXIT
dpkg-deb -x "$pkg" "$work/root"
modules="$work/root/lib/modules/$version"
[[ -s $modules/modules.dep ]] || fail "missing module index for $version"
dtb=sm8550-xiaomi-sheng.dtb
boot="$work/root/boot"
target="$work/stage/EFI/Debian"
mkdir -p "$target"
gzip -dc "$boot/Image.gz" > "$target/Image"
[[ $(od -An -tx1 -j56 -N4 "$target/Image" | tr -d '[:space:]') == 41524d64 ]] ||
    fail 'invalid ARM64 Image magic'
install -m 0644 "$boot/$dtb" "$target/$dtb"
compatible=$(fdtget -t s "$target/$dtb" / compatible)
[[ " $compatible " == *" xiaomi,sheng "* ]] || fail 'DTB is not for xiaomi,sheng'
(
    cd "$work/stage"
    printf '%s\n' "$version" > kernel-version.txt
    sha256sum EFI/Debian/Image "EFI/Debian/$dtb" > SHA256SUMS
)
mv -nT -- "$work/stage" "$out"
[[ ! -e $work/stage ]] || fail 'output was created concurrently'
printf 'Exported %s to %s\n' "$version" "$out"
