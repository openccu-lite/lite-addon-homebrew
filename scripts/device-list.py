#!/usr/bin/env python3
"""The device list of a released set as a Markdown table, for the READMEs.

    scripts/device-list.py <devices.json>                              # print the table
    scripts/device-list.py --update README.md README.en.md <devices.json>   # replace it between the markers

The markers are the lines "<!-- devices -->" and "<!-- /devices -->".
"""
import json
import re
import sys

START, END = "<!-- devices -->", "<!-- /devices -->"


def table(devices, lang):
    head = ("| Gerätetyp | Beschreibung | Modell-ID | Datei |" if lang == "de"
            else "| Device type | Description | Model id | File |")
    rows = [head, "| --- | --- | --- | --- |"]
    for d in devices:
        desc = d["description"].replace("|", "\\|")
        rows.append(f"| `{d['type']}` | {desc} | {', '.join(d['model_ids'])} | `{d['file']}` |")
    return "\n".join(rows) + "\n"


def main(argv):
    if argv[:1] == ["--update"]:
        *readmes, devices_path = argv[1:]
        devices = json.load(open(devices_path, encoding="utf-8"))["devices"]
        for path in readmes:
            text = open(path, encoding="utf-8").read()
            lang = "en" if path.endswith(".en.md") else "de"
            new, n = re.subn(re.escape(START) + r".*?" + re.escape(END),
                             lambda _: f"{START}\n{table(devices, lang)}{END}", text, flags=re.S)
            if n != 1:
                print(f"{path}: no device-list markers", file=sys.stderr)
                return 1
            open(path, "w", encoding="utf-8").write(new)
        return 0
    devices = json.load(open(argv[0], encoding="utf-8"))["devices"]
    sys.stdout.write(table(devices, "de"))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
