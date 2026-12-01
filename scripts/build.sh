#!/bin/sh
#
#   Builds the addon package from an extracted HB set (scripts/extract.py):
#   dist/homebrew-<version>.tar.gz and its .sha256, one package for every architecture (data and
#   shell scripts only; the asset name the manifest's release.fallback_asset resolves).
#
#     VERSION=3.89.15 scripts/build.sh <extracted dir>
#
#   The manifest's "version" is set to VERSION in the package; a release (release.yml) checks that
#   the committed manifest says the same.
#
set -eu
cd "$(dirname "$0")/.."
DATA=${1:?usage: VERSION=x.y.z $0 <extracted dir>}
VERSION=${VERSION:-0.0.0-dev}
case "$VERSION" in
  *[!A-Za-z0-9.+-]*|'') echo "bad version $VERSION" >&2; exit 1 ;;
esac
for f in rftypes img/devices/50 img/devices/250 devdb.tcl devices.json SOURCE.json; do
  [ -e "$DATA/$f" ] || { echo "$DATA has no $f: run scripts/extract.py first" >&2; exit 1; }
done

stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
mkdir -p "$stage/homebrew/LICENSES"
cp addon/update_script "$stage/"
python3 -I - addon/openccu-lite.json "$stage/openccu-lite.json" "$VERSION" <<'PY'
import json, sys
src, dst, version = sys.argv[1:]
m = json.load(open(src, encoding="utf-8"))
m["version"] = version
open(dst, "w", encoding="utf-8").write(json.dumps(m, indent=2, ensure_ascii=False) + "\n")
PY
cp -a addon/homebrew/. "$stage/homebrew/"
cp -a "$DATA/rftypes" "$DATA/img" "$stage/homebrew/"
cp "$DATA/devdb.tcl" "$DATA/devices.json" "$DATA/SOURCE.json" "$stage/homebrew/"
cp NOTICE.md "$stage/homebrew/"
cp LICENSES/Apache-2.0.txt "$stage/homebrew/LICENSES/"
cp LICENSE "$stage/homebrew/LICENSES/MIT.txt"
printf 'VERSION_ADDON=%s\n' "$VERSION" > "$stage/homebrew/versions"
find "$stage" \( -name '._*' -o -name '.DS_Store' \) -exec rm -f {} +
find "$stage" -type d -exec chmod 755 {} +
find "$stage" -type f -exec chmod 644 {} +
chmod 755 "$stage/update_script" "$stage/homebrew/rc.d"

mkdir -p dist
out=dist/homebrew-$VERSION.tar.gz
rm -f "$out" "$out.sha256"
# reproducible: fixed owner, order and time; gzip without a name or time stamp
COPYFILE_DISABLE=1 tar --owner=root --group=root --numeric-owner --sort=name --mtime='2026-01-01 00:00Z' \
  -cf - -C "$stage" . | gzip -n -9 > "$out"
(cd dist && sha256sum "$(basename "$out")" > "$(basename "$out").sha256")
echo "built $out"
