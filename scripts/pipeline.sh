#!/bin/sh
#
#   The whole build: fetch the pinned OpenCCU-Base revision, extract the HB set, build the package.
#
#     scripts/pipeline.sh                    # upstream.json's ref (a release tag, or a commit on top of one)
#     REF=3.89.15 scripts/pipeline.sh        # another ref (the auto-release's candidate)
#     VERSION=3.89.15 scripts/pipeline.sh    # the package's version (default 0.0.0-dev)
#
#   Leaves build/upstream (the sparse checkout), build/data (the extracted set) and dist/. Whether
#   a pin may be released is scripts/version.py check's question (release.yml), not this script's.
#
set -eu
cd "$(dirname "$0")/.."
cfg() { python3 -I -c 'import json,sys; v=json.load(open("upstream.json"))[sys.argv[1]]; print("" if v is None else v)' "$1"; }
REPO=${REPO:-$(cfg repository)}
REF=${REF:-$(cfg ref)}
[ -n "$REF" ] || { echo "upstream.json pins no OpenCCU-Base revision" >&2; exit 1; }
rm -rf build/upstream build/data
mkdir -p build
commit=$(scripts/fetch-upstream.sh "$REPO" "$REF" build/upstream)
echo "OpenCCU-Base $REF = $commit"
python3 -I scripts/extract.py --source build/upstream --out build/data --repo "$REPO" --ref "$REF" --commit "$commit"
VERSION=${VERSION:-0.0.0-dev} scripts/build.sh build/data
