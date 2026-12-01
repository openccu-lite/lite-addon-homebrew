#!/usr/bin/env python3
"""Pin upstream.json to an OpenCCU-Base revision and set the manifest's version.

    scripts/set-pin.py <tag> <commit> [<version>]                      # a release tag (the normal case)
    scripts/set-pin.py --note <text> <tag> <commit> [<version>]        # a commit on top of <tag>

A tag pin is ref = tag = stock_ref = <tag>. A commit pin (a release made by hand before OpenCCU-Base
tagged the change) is ref = <commit>, tag = stock_ref = <tag>, and a note that says plainly what the
commit is; a later tag pin removes the note.
"""
import json
import sys

args = sys.argv[1:]
note = None
if args[:1] == ["--note"]:
    note, args = args[1], args[2:]
tag, commit = args[0], args[1]
u = json.load(open("upstream.json", encoding="utf-8"))
u.pop("dry_run_ref", None)
u["ref"] = commit if note else tag
u["commit"] = commit
u["tag"] = tag
u["stock_ref"] = tag
if note:
    u["note"] = note
else:
    u.pop("note", None)
order = ["repository", "tag", "ref", "commit", "stock_ref", "note"]
u = {k: u[k] for k in order if k in u} | {k: v for k, v in u.items() if k not in order}
open("upstream.json", "w", encoding="utf-8").write(json.dumps(u, indent=1) + "\n")
if len(args) > 2:
    m = json.load(open("addon/openccu-lite.json", encoding="utf-8"))
    m["version"] = args[2]
    open("addon/openccu-lite.json", "w", encoding="utf-8").write(json.dumps(m, indent=2, ensure_ascii=False) + "\n")
