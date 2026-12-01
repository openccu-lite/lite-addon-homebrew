#!/usr/bin/env python3
"""Compare two extracted HB sets: the released one (data/, committed at every release) and a new
one (build/data). Prints the change as Markdown for the changelog and the release notes, and the
version bump it calls for.

    scripts/diff-sets.py <old dir> <new dir> [--tag <tag>] [--markdown <file>] [--github-output <file>]

--tag is the OpenCCU-Base release tag the new set is named after, when its ref is a commit on top of
that tag (the notes then say so instead of naming a bare commit).

<old dir> may be missing or empty (the first release). The kind of change (the version itself is the upstream tag, scripts/version.py):
  none   no data file changed (a new upstream tag that did not touch the HB set): still released
         under the new tag, with the note that it only follows OpenCCU-Base
  patch  descriptions, pictures or database entries changed, no type added or removed
  minor  device types added
  major  device types removed: users may have such devices paired, so this is never released
         automatically (auto-release.yml opens an issue instead)
"""
import argparse
import json
import sys
from pathlib import Path

ORDER = ["none", "patch", "minor", "major"]


def load(d):
    d = Path(d)
    if not (d / "SOURCE.json").is_file():
        return {"files": {}, "upstream": {}}, []
    source = json.loads((d / "SOURCE.json").read_text(encoding="utf-8"))
    devices = json.loads((d / "devices.json").read_text(encoding="utf-8"))["devices"]
    return source, devices


def diff(old_dir, new_dir):
    old_src, old_dev = load(old_dir)
    new_src, new_dev = load(new_dir)
    old_files, new_files = old_src["files"], new_src["files"]
    changed_files = sorted(f for f in new_files if f in old_files and old_files[f] != new_files[f])
    added_files = sorted(set(new_files) - set(old_files))
    removed_files = sorted(set(old_files) - set(new_files))

    def types(devs):
        return {d["type"]: d for d in devs}
    o, n = types(old_dev), types(new_dev)
    added = sorted(set(n) - set(o), key=str.lower)
    removed = sorted(set(o) - set(n), key=str.lower)
    changed = []
    for t in sorted(set(o) & set(n), key=str.lower):
        files_of = {f"rftypes/{d['file']}" for d in new_dev if d["type"] == t} | \
                   {f"rftypes/{d['file']}" for d in old_dev if d["type"] == t}
        pics = {"img/devices/" + u.removeprefix("/config/img/devices/") for u in n[t]["images"].values()}
        touched = files_of | pics
        if touched & set(changed_files + added_files + removed_files) or o[t] != n[t]:
            changed.append(t)

    if not (changed_files or added_files or removed_files):
        bump = "none"
    elif removed:
        bump = "major"
    elif added:
        bump = "minor"
    else:
        bump = "patch"
    return {
        "bump": bump, "added": added, "removed": removed, "changed": changed,
        "files": {"changed": changed_files, "added": added_files, "removed": removed_files},
        "old": old_src.get("upstream", {}), "new": new_src.get("upstream", {}),
        "count": len(n), "first": not old_files,
    }


def is_commit(ref):
    return isinstance(ref, str) and len(ref) == 40 and all(c in "0123456789abcdef" for c in ref)


def markdown(d, tag=None):
    new = d["new"]
    repo = new.get("repository", "").rstrip("/")
    lines = []
    commit_link = f"[`{new.get('commit', '')[:12]}`]({repo}/commit/{new.get('commit')})"
    if is_commit(new.get("ref")) and tag:
        src = f"OpenCCU-Base [{tag}]({repo}/tree/{tag}) plus the later commits up to {commit_link}"
    else:
        src = f"OpenCCU-Base [{new.get('ref')}]({repo}/tree/{new.get('ref')}) (commit {commit_link})"
    if d["first"]:
        lines.append(f"- The homebrew devices of {src}: {d['count']} device types.")
    else:
        old = d["old"]
        old_ref = old.get("ref")
        old_ref = f"`{old_ref[:12]}`" if is_commit(old_ref) else f"{old_ref} (`{old.get('commit', '')[:12]}`)"
        lines.append(f"- Device data from {src}, before {old_ref}.")
    if d["added"] and not d["first"]:
        lines.append("- New device types: " + ", ".join(f"`{t}`" for t in d["added"]) + ".")
    if d["changed"]:
        lines.append("- Changed device types: " + ", ".join(f"`{t}`" for t in d["changed"]) + ".")
    if d["removed"]:
        lines.append("- Removed device types: " + ", ".join(f"`{t}`" for t in d["removed"]) + ".")
    other = [f for f in d["files"]["changed"] + d["files"]["added"] + d["files"]["removed"]
             if f in ("devdb.tcl", "devices.json")]
    if d["bump"] == "none":
        lines.append(f"- No change to the device data; follows OpenCCU-Base {tag or new.get('ref')}.")
    elif other and not (d["added"] or d["changed"] or d["removed"]):
        lines.append("- Changed device database entries.")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("old")
    ap.add_argument("new")
    ap.add_argument("--tag")
    ap.add_argument("--markdown")
    ap.add_argument("--github-output")
    a = ap.parse_args(argv)
    d = diff(a.old, a.new)
    md = markdown(d, a.tag)
    if a.markdown:
        Path(a.markdown).write_text(md, encoding="utf-8")
    if a.github_output:
        with open(a.github_output, "a", encoding="utf-8") as f:
            f.write(f"bump={d['bump']}\n")
            f.write(f"summary=+{len(d['added'])} ~{len(d['changed'])} -{len(d['removed'])} types\n")
    print(json.dumps({k: d[k] for k in ("bump", "added", "changed", "removed")}, indent=1))
    print(md, end="")
    return 0


if __name__ == "__main__":
    sys.exit(main())
