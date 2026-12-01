#!/bin/sh
#
#   Prepares a release from an OpenCCU-Base release tag: pins it, extracts and tests the HB set,
#   compares it with the released set (data/), sets the version and writes the changelog entry.
#   Leaves the changes in the working tree and the package in dist/; commits nothing.
#
#     scripts/prepare-release.sh <upstream tag> [<version>]
#     scripts/prepare-release.sh --commit <sha> --note <text> <upstream tag> [<version>]
#
#   The version is the OpenCCU-Base tag (3.89.15). Without <version> it is the tag, or the tag with
#   the next fourth part when the current version already is that tag (scripts/version.py next). A
#   repackaging of unchanged upstream data names its version: scripts/prepare-release.sh 3.89.14
#   3.89.14.1. --commit builds from a commit on top of <tag> instead of the tag itself (a release by
#   hand before OpenCCU-Base tagged the change; the first release, 3.89.14 plus the merge of
#   OpenCCU-Base's pull request #414, was made so); --note is the sentence upstream.json keeps about
#   it. Exit codes:
#     0  prepared
#     3  nothing to release: the tag is the one the current version already follows and changes
#        nothing in the HB set (upstream.json is still pinned). A new tag is always released, also
#        when its HB set is unchanged (the version follows OpenCCU-Base's releases).
#     4  device types were removed: a release only with FORCE=1 and a hand-written note
#     5  the tag has no HB set (an OpenCCU-Base release before the homebrew devices)
#
set -eu
cd "$(dirname "$0")/.."
COMMIT=
NOTE=
while [ $# -gt 0 ]; do
  case "$1" in
    --commit) COMMIT=${2:?--commit needs a commit}; shift 2 ;;
    --note) NOTE=${2:?--note needs a text}; shift 2 ;;
    *) break ;;
  esac
done
TAG=${1:?usage: $0 [--commit <sha> --note <text>] <upstream tag> [<version>]}
VERSION=${2:-}
case "$TAG" in
  *[!0-9.]*|.*|*.|'') echo "$TAG is not an OpenCCU-Base release tag (x.y.z)" >&2; exit 2 ;;
esac
if [ -n "$COMMIT" ]; then
  echo "$COMMIT" | grep -Eq '^[0-9a-f]{40}$' || { echo "--commit takes a full commit id" >&2; exit 2; }
  [ -n "$NOTE" ] || { echo "--commit needs --note: upstream.json must say what the commit is" >&2; exit 2; }
fi
REF=${COMMIT:-$TAG}

out=$(mktemp)
trap 'rm -f "$out"' EXIT
if ! REF=$REF VERSION=0.0.0-candidate scripts/pipeline.sh > "$out" 2>&1; then
  cat "$out"
  if grep -q 'holds no hb-\*.xml' "$out"; then exit 5; fi
  exit 1
fi
cat "$out"
commit=$(python3 -I -c 'import json; print(json.load(open("build/data/SOURCE.json"))["upstream"]["commit"])')
if [ -n "$COMMIT" ] && [ "$commit" != "$COMMIT" ]; then echo "fetched $commit, not $COMMIT" >&2; exit 1; fi
pin() { if [ -n "$NOTE" ]; then python3 -I scripts/set-pin.py --note "$NOTE" "$@"; else python3 -I scripts/set-pin.py "$@"; fi; }

current=$(python3 -I -c 'import json; print(json.load(open("addon/openccu-lite.json"))["version"])')
rm -f build/diff.env
python3 -I scripts/diff-sets.py data build/data --tag "$TAG" --markdown build/changes.md --github-output build/diff.env
bump=$(sed -n 's/^bump=//p' build/diff.env)
case "$bump" in
  none) [ -n "$VERSION" ] || python3 -I scripts/version.py follows "$current" "$TAG" || \
          { echo "OpenCCU-Base $TAG changes nothing in the HB set and is already released"; \
          pin "$TAG" "$commit"; exit 3; } ;;
  major) [ "${FORCE:-}" = 1 ] || { echo "OpenCCU-Base $TAG removes device types: release by hand (FORCE=1)"; exit 4; } ;;
esac

[ -n "$VERSION" ] || VERSION=$(python3 -I scripts/version.py next "$current" "$TAG")
echo "version $current -> $VERSION ($bump)"

pin "$TAG" "$commit" "$VERSION"
python3 -I scripts/version.py check "$VERSION"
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
echo "prepared $VERSION from OpenCCU-Base $REF ($commit)"
