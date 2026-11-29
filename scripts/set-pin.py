#!/usr/bin/env python3
"""Pin upstream.json to an OpenCCU-Base release tag and commit, and set the manifest's version.

    scripts/set-pin.py <tag> <commit> [<version>]
"""
import json
import sys

tag, commit = sys.argv[1], sys.argv[2]
u = json.load(open("upstream.json", encoding="utf-8"))
u["ref"], u["commit"] = tag, commit
u["stock_ref"] = tag
open("upstream.json", "w", encoding="utf-8").write(json.dumps(u, indent=1) + "\n")
if len(sys.argv) > 3:
    m = json.load(open("addon/openccu-lite.json", encoding="utf-8"))
    m["version"] = sys.argv[3]
    open("addon/openccu-lite.json", "w", encoding="utf-8").write(json.dumps(m, indent=2, ensure_ascii=False) + "\n")
