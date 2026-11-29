#!/bin/bash
#
# The rfd load test: the real rfd of a stock OpenCCU-Base release, built and driven by hm-radio-simulator
# (github.com/openccu-lite/hm-radio-simulator), reads its stock device descriptions plus the extracted HB set - as on
# openccu-lite, where the system links the addon's descriptions beside the image's - and the simulator's device-type
# sweep creates one virtual device of every type (addVirtualDeviceInstance, the announcement built from the type's
# match conditions) and reads its description, paramset descriptions, paramsets and values. test/check_rfd_sweep.py
# then requires every HB type to be instantiated as itself, with channels, and rfd alive.
#
#   test/rfd-load.sh <extracted dir> [<results dir>]
#
# Environment:
#   HMRS_REPO, HMRS_COMMIT   the simulator to build (pinned below)
#   HMRS_BASE_REF            the stock OpenCCU-Base the daemons are built from (default: upstream.json's stock_ref)
#   HMRS_IMAGE               an image to use instead of building one
#   HMRS_VARIANT             release (default) or asan (rfd built with ASan/UBSan; a sanitizer report fails the test)
#
set -euo pipefail

HERE=$(cd "$(dirname "$0")/.." && pwd)
DATA=$(cd "${1:?usage: $0 <extracted dir> [<results dir>]}" && pwd)
RESULTS=${2:-${HERE}/build/rfd-load}
HMRS_REPO=${HMRS_REPO:-https://github.com/openccu-lite/hm-radio-simulator.git}
HMRS_COMMIT=${HMRS_COMMIT:-86ace2378d2c15ecf67398d7c2d8bfca194164f0}
HMRS_BASE_REF=${HMRS_BASE_REF:-$(python3 -c 'import json,sys; print(json.load(open(sys.argv[1]))["stock_ref"])' "${HERE}/upstream.json")}
HMRS_VARIANT=${HMRS_VARIANT:-release}

[ -d "${DATA}/rftypes" ] || { echo "no rftypes/ in ${DATA}" >&2; exit 2; }

if [ -z "${HMRS_IMAGE:-}" ]; then
  HMRS_IMAGE="lite-addon-homebrew-hmrs:${HMRS_BASE_REF}"
  src=$(mktemp -d)
  trap 'rm -rf "${src}"' EXIT
  git -C "${src}" init -q
  git -C "${src}" fetch -q --depth 1 "${HMRS_REPO}" "${HMRS_COMMIT}"
  git -C "${src}" -c advice.detachedHead=false checkout -q FETCH_HEAD
  docker build -q -f "${src}/docker/Dockerfile" --target test \
    --build-arg "BASE_REF=${HMRS_BASE_REF}" --build-arg "DAEMON_VARIANTS=release asan" \
    -t "${HMRS_IMAGE}" "${src}"
fi

rm -rf "${RESULTS}"
mkdir -p "${RESULTS}"
RESULTS=$(cd "${RESULTS}" && pwd)   # docker takes a relative path for a volume name
# the image's descriptions without any HB file (a stock release after OpenCCU-Base#414 brings them itself; openccu-lite
# keeps them out of its image), plus the extracted set
docker run --rm --init --cap-add SYS_NICE \
  -v "${DATA}/rftypes:/hb:ro" -v "${RESULTS}:/results" \
  -e HMRS_VARIANT="${HMRS_VARIANT}" \
  -e HMRS_TEST_FILES=test/daemon/rfd-sweep.test.js \
  -e HMRS_TEST_NAME_PATTERN='device-type sweep' \
  --entrypoint bash "${HMRS_IMAGE}" -c '
    set -e
    mkdir -p /tmp/rftypes
    for f in /opt/openccu-base/rftypes/*; do
      case "${f##*/}" in hb-*|hb_*|HB-*|HB_*) ;; *) cp -a "$f" /tmp/rftypes/ ;; esac
    done
    cp /hb/*.xml /tmp/rftypes/
    echo "rftypes: $(ls /opt/openccu-base/rftypes | wc -l) in the image, $(ls /hb | wc -l) HB, $(ls /tmp/rftypes | wc -l) together"
    export HMRS_RFTYPES=/tmp/rftypes
    exec scripts/docker-entrypoint.sh npm' | tee "${RESULTS}/run.log"
status=${PIPESTATUS[0]}
python3 -I "${HERE}/test/check_rfd_sweep.py" "${RESULTS}/${HMRS_VARIANT}/sweep/rfd-types.json" "${DATA}/devices.json" || status=1
exit "${status}"
