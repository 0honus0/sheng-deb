#!/usr/bin/env bash
set -euo pipefail
exporter=$(realpath "$(dirname "$0")/../scripts/export-esp.sh")
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
mkdir -p pkg/{DEBIAN,boot,lib/modules/7.3.4-sheng}
cat > pkg/DEBIAN/control <<'CONTROL'
Package: linux-xiaomi-sheng
Version: 7.3.4-sheng
Architecture: arm64
Maintainer: Test <test@example.org>
Description: Synthetic kernel package for export tests
CONTROL
echo 'kernel/fixture.ko:' > pkg/lib/modules/7.3.4-sheng/modules.dep
printf '%056dARMd0000' 0 > Image
gzip -c Image > pkg/boot/Image.gz
dtb=sm8550-xiaomi-sheng.dtb
make_dtb() {
    printf '/dts-v1/; / { compatible = "%s", "qcom,sm8550"; };\n' "$1" |
        dtc -I dts -O dtb -o "pkg/boot/$dtb"
}
pack_fixture() {
    dpkg-deb --build --root-owner-group pkg fixture.deb >/dev/null
}
reject_fixture() {
    pack_fixture
    if "$exporter" fixture.deb output 2>error; then
        echo "Unexpected success: $1" >&2
        exit 1
    fi
    grep -F "$1" error
    [[ ! -e output ]]
}
make_dtb xiaomi,sheng
pack_fixture
"$exporter" fixture.deb 'stage 1'
(cd 'stage 1' && sha256sum -c SHA256SUMS)
cmp Image 'stage 1/EFI/Debian/Image'
cmp "pkg/boot/$dtb" "stage 1/EFI/Debian/$dtb"
grep -Fx '7.3.4-sheng' 'stage 1/kernel-version.txt'
if "$exporter" fixture.deb 'stage 1' 2>error; then exit 1; fi
grep -F 'output already exists' error
cmp Image 'stage 1/EFI/Debian/Image'

make_dtb xiaomi,sheng-other
reject_fixture 'DTB is not for xiaomi,sheng'
make_dtb xiaomi,sheng
head -c 64 /dev/zero | gzip > pkg/boot/Image.gz
reject_fixture 'invalid ARM64 Image magic'
gzip -c Image > pkg/boot/Image.gz
mv pkg/lib/modules/7.3.4-sheng pkg/lib/modules/other
reject_fixture 'missing module index'
sed -i 's/Architecture: arm64/Architecture: amd64/' pkg/DEBIAN/control
reject_fixture 'expected arm64'
sed -i 's/Package: linux-xiaomi-sheng/Package: unrelated/' pkg/DEBIAN/control
reject_fixture 'wrong package'
if compgen -G '.sheng-esp.*' >/dev/null; then exit 1; fi
echo 'PASS: export-esp'
