#!/bin/sh
#
#   Prepares a release from an OpenCCU-Base release tag: pins it, extracts and tests the HB set,
#   compares it with the released set (data/), sets the version and writes the changelog entry.
#   Leaves the changes in the working tree and the package in dist/; commits nothing.
#
#     scripts/prepare-release.sh <upstream tag> [<version>]
#
#   Without <version> the version follows the change (scripts/diff-sets.py): the first release is
#   1.0.0, then minor for new device types, patch for changed data. Exit codes:
#     0  prepared
#     3  the tag changes nothing in the HB set (nothing to release; upstream.json is still pinned)
#     4  device types were removed: a release only with FORCE=1 and a hand-written note
#     5  the tag has no HB set (an OpenCCU-Base release before the homebrew devices)
#
set -eu
cd "$(dirname "$0")/.."
TAG=${1:?usage: $0 <upstream tag> [<version>]}
VERSION=${2:-}
case "$TAG" in
  *[!0-9.]*|.*|*.|'') echo "$TAG is not an OpenCCU-Base release tag (x.y.z)" >&2; exit 2 ;;
esac

out=$(mktemp)
trap 'rm -f "$out"' EXIT
if ! REF=$TAG VERSION=0.0.0-candidate scripts/pipeline.sh > "$out" 2>&1; then
  cat "$out"
  if grep -q 'holds no hb-\*.xml' "$out"; then exit 5; fi
  exit 1
fi
cat "$out"
commit=$(python3 -I -c 'import json; print(json.load(open("build/data/SOURCE.json"))["upstream"]["commit"])')

rm -f build/diff.env
python3 -I scripts/diff-sets.py data build/data --markdown build/changes.md --github-output build/diff.env
bump=$(sed -n 's/^bump=//p' build/diff.env)
case "$bump" in
  none) [ -n "$VERSION" ] || { echo "OpenCCU-Base $TAG changes nothing in the HB set"; \
          python3 -I scripts/set-pin.py "$TAG" "$commit"; exit 3; } ;;
  major) [ "${FORCE:-}" = 1 ] || { echo "OpenCCU-Base $TAG removes device types: release by hand (FORCE=1)"; exit 4; } ;;
esac

current=$(python3 -I -c 'import json; print(json.load(open("addon/openccu-lite.json"))["version"])')
if [ -z "$VERSION" ]; then
  VERSION=$(python3 -I - "$current" "$bump" <<'PY'
import sys
cur, bump = sys.argv[1:]
major, minor, patch = (int(x) for x in cur.split("-")[0].split("+")[0].split("."))
if (major, minor, patch) == (0, 0, 0):
    print("1.0.0")
elif bump in ("minor", "major"):
    print(f"{major}.{minor + 1}.0")
else:
    print(f"{major}.{minor}.{patch + 1}")
PY
)
fi
echo "version $current -> $VERSION ($bump)"

python3 -I scripts/set-pin.py "$TAG" "$commit" "$VERSION"
rm -rf data
mkdir -p data
cp build/data/SOURCE.json build/data/devices.json data/
python3 -I - "$VERSION" build/changes.md <<'PY'
import datetime, re, sys
version, changes = sys.argv[1:]
text = open("CHANGELOG.md", encoding="utf-8").read()
if re.search(r"^## \[" + re.escape(version) + r"\]", text, re.M):
    sys.exit(0)
marker = "## [Unreleased]\n"
i = text.index(marker) + len(marker)
j = text.find("\n## [", i)
j = len(text) if j < 0 else j + 1
unreleased = text[i:j].strip()
entry = f"## [{version}] - {datetime.date.today().isoformat()}\n\n" + open(changes, encoding="utf-8").read()
if unreleased:
    entry += unreleased + "\n"
text = text[:i] + "\n" + entry + ("\n" + text[j:] if text[j:] else "")
open("CHANGELOG.md", "w", encoding="utf-8").write(text)
PY
python3 -I scripts/device-list.py data/devices.json > build/device-list.md
python3 -I scripts/device-list.py --update README.md README.en.md data/devices.json
rm -f dist/homebrew-0.0.0-candidate.tar.gz dist/homebrew-0.0.0-candidate.tar.gz.sha256
VERSION=$VERSION scripts/build.sh build/data
echo "prepared $VERSION from OpenCCU-Base $TAG ($commit)"
