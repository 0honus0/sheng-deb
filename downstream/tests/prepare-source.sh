#!/usr/bin/env bash
# Exercise the standalone tool without network access or a checkout of the fork.
set -euo pipefail
base=$(realpath "$(dirname "$0")/..")
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
cd "$tmp"
mkdir -p scripts patches/sample
cp "$base/scripts/prepare-source.py" scripts/
git init -q upstream
echo original > upstream/value
git -C upstream add value
git -C upstream -c user.name=test -c user.email=test@example.org commit -qm base
sha=$(git -C upstream rev-parse HEAD)
cat > versions.toml <<TOML
[sample]
url = "$tmp/upstream"
commit = "$sha"
patches = "sample"
TOML
for change in first second; do
    echo "$change" > upstream/value
    git -C upstream diff > "patches/sample/$change.patch"
    git -C upstream add value
    echo "$change.patch" >> patches/sample/series
done
git -C upstream -c user.name=test -c user.email=test@example.org commit -qm newer
scripts/prepare-source.py sample --check
scripts/prepare-source.py sample --out 'source tree' -- sh -ec 'grep -qx second value && cp value result'
grep -qx second 'source tree/result'
test "$(git -C 'source tree' rev-parse HEAD)" = "$sha"
if scripts/prepare-source.py sample --out 'source tree' 2>err; then exit 1; fi
grep -q 'already exists' err
grep -qx second 'source tree/result'

reject() {
    if scripts/prepare-source.py sample --out failed -- touch "$tmp/ran" 2>err; then exit 1; fi
    test ! -e failed && test ! -e ran || exit 1
    grep -q "$1" err
}
echo first.patch > patches/sample/series
reject 'unlisted'
echo first.patch >> patches/sample/series
reject 'duplicate'
printf 'second.patch\nfirst.patch\n' > patches/sample/series
reject 'git.*apply'
printf 'first.patch\nsecond.patch\nmissing.patch\n' > patches/sample/series
reject 'missing patch'
echo 'PASS: prepare-source'
