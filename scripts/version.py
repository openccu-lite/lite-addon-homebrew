#!/usr/bin/env python3
"""The addon's version and the upstream pin: the version is the OpenCCU-Base release tag the data
comes from (3.89.14), and a repackaging of the same upstream data takes a fourth part (3.89.14.1).

    scripts/version.py next <current version> <tag>     # the version a release from <tag> gets
    scripts/version.py check <version> [upstream.json]  # may <version> be released from the pin?
    scripts/version.py newer <tag> <pinned tag>         # exit 0 when <tag> is newer than the pin
    scripts/version.py follows <current version> <tag>  # exit 0 when <tag> needs a release of its own

Every OpenCCU-Base release tag gets a release, also when its HB set is unchanged: the addon's
version follows OpenCCU-Base. Only the tag the current version already is (or repackages) does not.

check refuses a dry run: the pin must be a release tag (ref == tag), or a commit on top of a release
tag (a 40-digit ref, the tag it is named after in "tag", and a "note" that says what it is - the
first release, 3.89.14 plus the merge of OpenCCU-Base's pull request #414, was made so). The version
must be the tag or the tag with a fourth part.
"""
import json
import re
import sys

TAG_RE = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+$")
COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")


def parts(v):
    return tuple(int(x) for x in v.split("."))


def is_tag(tag):
    return bool(TAG_RE.match(tag or ""))


def next_version(current, tag):
    """The version of a release from upstream <tag> after <current>: the tag itself, or the next
    fourth part when <current> already is that tag (a repackaging, or a re-pin within one tag)."""
    if not is_tag(tag):
        raise ValueError(f"{tag} is not an OpenCCU-Base release tag (x.y.z)")
    cur = current or ""
    if cur == tag or cur.startswith(tag + "."):
        rest = cur[len(tag) + 1:] if cur != tag else "0"
        if not rest.isdigit():
            raise ValueError(f"current version {cur} is neither {tag} nor {tag}.<n>")
        return f"{tag}.{int(rest) + 1}"
    if re.match(r"^[0-9]+(\.[0-9]+){2,3}$", cur) and parts(cur)[:3] > parts(tag):
        raise ValueError(f"{tag} is older than the current version {cur}")
    return tag


def follows(current, tag):
    """Whether a release from <tag> is due although its HB set is unchanged: yes for every tag
    the current version is not already named after."""
    cur = current or ""
    return not (cur == tag or cur.startswith(tag + "."))


def check(version, upstream):
    """The reasons <version> may not be released from the pin <upstream> (empty: it may)."""
    problems = []
    ref, commit, tag = upstream.get("ref"), upstream.get("commit"), upstream.get("tag")
    if not is_tag(tag):
        problems.append(f"upstream.json names no OpenCCU-Base release tag ({tag})")
        return problems
    if not COMMIT_RE.match(commit or ""):
        problems.append(f"upstream.json pins no commit ({commit})")
    if ref == tag:
        pass
    elif COMMIT_RE.match(ref or "") and ref == commit:
        if not (upstream.get("note") or "").strip():
            problems.append("a commit pin needs a note that says what it is")
    else:
        problems.append(f"upstream.json pins neither the tag {tag} nor a commit ({ref}): never released from a dry run")
    if not (version == tag or re.match("^" + re.escape(tag) + r"\.[1-9][0-9]*$", version or "")):
        problems.append(f"version {version} is neither {tag} nor {tag}.<n>")
    if upstream.get("stock_ref") != tag:
        problems.append(f"stock_ref {upstream.get('stock_ref')} is not the tag {tag}")
    return problems


def main(argv):
    cmd, *args = argv
    if cmd == "next":
        print(next_version(*args))
        return 0
    if cmd == "check":
        version = args[0]
        upstream = json.load(open(args[1] if len(args) > 1 else "upstream.json", encoding="utf-8"))
        problems = check(version, upstream)
        for p in problems:
            print(p, file=sys.stderr)
        return 1 if problems else 0
    if cmd == "follows":
        return 0 if follows(*args) else 1
    if cmd == "newer":
        tag, pinned = args
        return 0 if not is_tag(pinned) or parts(tag) > parts(pinned) else 1
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except ValueError as e:
        print(e, file=sys.stderr)
        sys.exit(1)
