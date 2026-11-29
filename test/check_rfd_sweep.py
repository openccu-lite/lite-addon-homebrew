#!/usr/bin/env python3
"""Checks hm-radio-simulator's type-sweep record (rfd-types.json) for the HB set: every type of
devices.json was instantiated by rfd as itself, with at least one channel and a readable VALUES or
MASTER paramset description somewhere.

    test/check_rfd_sweep.py <rfd-types.json> <devices.json>
"""
import json
import sys


def check(record, devices):
    problems = []
    for d in devices:
        key = f"{d['file']}/{d['type']}"
        entry = record.get(key)
        if entry is None:
            problems.append(f"{key}: not in the sweep (the simulator could not read the description)")
            continue
        if "added" in entry:
            problems.append(f"{key}: not instantiated: {entry['added']}")
            continue
        if entry.get("type") != d["type"]:
            problems.append(f"{key}: instantiated as {entry.get('type')}")
        if not entry.get("channels"):
            problems.append(f"{key}: no channels")
        described = any(isinstance(a.get(k), list) for a in entry.get("addresses", {}).values() for k in ("VALUES", "MASTER"))
        if not described:
            problems.append(f"{key}: no paramset description answered")
    return problems


def main(argv):
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        record = json.load(open(argv[1], encoding="utf-8"))
    except OSError as error:
        print(f"no sweep record: {error}", file=sys.stderr)
        return 1
    devices = json.load(open(argv[2], encoding="utf-8"))["devices"]
    problems = check(record, devices)
    for p in problems:
        print(p)
    print(f"rfd sweep: {len(devices) - len(problems)} of {len(devices)} HB types fine" if not problems
          else f"rfd sweep: {len(problems)} problems in {len(devices)} HB types")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
