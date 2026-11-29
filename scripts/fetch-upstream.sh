#!/bin/sh
#
#   Fetches the parts of an OpenCCU-Base revision the extractor reads, as a shallow sparse checkout:
#   the device descriptions, the WebUI's device pictures and device database, the licences.
#
#     scripts/fetch-upstream.sh <repository> <ref> <destdir>
#
#   <ref> is a tag, a branch, a commit or a pull request head (pull/414/head). Prints the commit.
#
set -eu
REPO=${1:?usage: $0 <repository> <ref> <destdir>}
REF=${2:?missing ref}
DEST=${3:?missing destdir}
[ ! -e "$DEST" ] || { echo "$DEST exists" >&2; exit 1; }
git init -q "$DEST"
git -C "$DEST" sparse-checkout set --no-cone \
  '/src/devicetypes/rftypes/' '/src/webui/www/config/img/devices/' '/src/webui/www_source/config/devdescr/' '/licenses/'
git -C "$DEST" fetch -q --depth 1 --filter=blob:none "$REPO" "$REF"
git -C "$DEST" -c advice.detachedHead=false checkout -q FETCH_HEAD
git -C "$DEST" rev-parse HEAD
