#!/bin/sh
#
#   The whole build: fetch the pinned OpenCCU-Base revision, extract the HB set, build the package.
#
#     scripts/pipeline.sh                    # upstream.json's ref (a release tag); its dry_run_ref while ref is null
#     REF=3.89.15 scripts/pipeline.sh        # another ref (the auto-release's candidate)
#     VERSION=1.0.0 scripts/pipeline.sh      # the package's version (default 0.0.0-dev)
#
#   Leaves build/upstream (the sparse checkout), build/data (the extracted set) and dist/.
#   DRY_RUN=1 is set in the environment of later steps' logs when the ref is the dry-run one: such a
#   build is never released (release.yml and auto-release.yml refuse a package whose SOURCE.json
#   names a ref that is not a release tag).
#
set -eu
cd "$(dirname "$0")/.."
cfg() { python3 -I -c 'import json,sys; v=json.load(open("upstream.json"))[sys.argv[1]]; print("" if v is None else v)' "$1"; }
REPO=${REPO:-$(cfg repository)}
REF=${REF:-$(cfg ref)}
if [ -z "$REF" ]; then
  REF=$(cfg dry_run_ref)
  echo "upstream.json pins no release tag yet: dry run against $REF (never released)"
fi
rm -rf build/upstream build/data
mkdir -p build
commit=$(scripts/fetch-upstream.sh "$REPO" "$REF" build/upstream)
echo "OpenCCU-Base $REF = $commit"
python3 -I scripts/extract.py --source build/upstream --out build/data --repo "$REPO" --ref "$REF" --commit "$commit"
VERSION=${VERSION:-0.0.0-dev} scripts/build.sh build/data
