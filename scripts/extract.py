#!/usr/bin/env python3
"""Extract the homebrew device set from an OpenCCU-Base source tree.

Takes exactly what rfd and the device pictures need (decision D-3 of the project): the HB device
descriptions of src/devicetypes/rftypes, the HB device pictures of src/webui/www/config/img/devices/
{50,250} and the HB entries of the WebUI's device database (src/webui/www_source/config/devdescr),
turned into a DEVDB fragment of the same shape as the image's DEVDB.tcl.

The HB set is every file whose name starts with "hb-" or "hb_" in those three directories (all of
them are files OpenCCU-Base#414 added; no stock file has such a name). The selection is checked
against the rest of the tree: a description outside the set that declares an "HB-" type, or a
stock description that declares one of the set's model ids, fails the run, as does a database
entry whose picture is in neither the set nor the stock pictures.

    scripts/extract.py --source <OpenCCU-Base checkout> --out <dir> \
        [--repo <url>] [--ref <tag or ref>] [--commit <sha>]

Writes <dir>/rftypes/*.xml, <dir>/img/devices/{50,250}/*.png, <dir>/devdb.tcl (ISO-8859-1, like
DEVDB.tcl), <dir>/devices.json (the device list: per type its file, model ids, description and
pictures) and <dir>/SOURCE.json (where it came from, and every file with its SHA-256). The output
depends on the input files only: no time stamps, sorted everywhere.

Python 3 standard library only.
"""
import argparse
import hashlib
import json
import re
import shutil
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

RFTYPES = Path("src/devicetypes/rftypes")
IMAGES = Path("src/webui/www/config/img/devices")
DEVDESCR = Path("src/webui/www_source/config/devdescr")
IMAGE_SIZES = ("50", "250")
URL_PREFIX = "/config/img/devices/"

HB_NAME = re.compile(r"^hb[-_]", re.IGNORECASE)
DECLARATION = re.compile(rb'^<\?xml[^>]*encoding="([^"]+)"', re.IGNORECASE)


class ExtractError(Exception):
    pass


def is_hb(name):
    return bool(HB_NAME.match(name))


# ---------------------------------------------------------------------------------------------
# device descriptions

def parse_description(path):
    """The types of one rftypes file: [{id, name, match: [(index, size, cond_op, const_value)]}]."""
    data = path.read_bytes()
    match = DECLARATION.match(data)
    if match and match.group(1).decode().lower() in ("utf-8", "utf8"):
        try:
            data.decode("utf-8")
        except UnicodeDecodeError as error:
            raise ExtractError(f"{path.name} declares UTF-8 but is not: {error}")
    try:
        root = ET.fromstring(data)
    except ET.ParseError as error:
        raise ExtractError(f"{path.name} is not well-formed: {error}")
    types = []
    for t in root.iter("type"):
        params = []
        for p in t.findall("parameter"):
            params.append((p.get("index", ""), p.get("size", ""), p.get("cond_op", "EQ"),
                           normalize_value(p.get("const_value", ""))))
        types.append({"id": t.get("id", ""), "name": t.get("name", ""), "match": sorted(params)})
    if not types:
        raise ExtractError(f"{path.name} declares no device type")
    return types


def normalize_value(value):
    """const_value as a number where it is one (0xF311 and 62225 are the same model id)."""
    v = value.strip()
    try:
        return str(int(v, 0))
    except ValueError:
        return v


def model_ids(t):
    """The model ids (index 10.0) a type matches."""
    return sorted({p[3] for p in t["match"] if p[0] in ("10.0", "10")})


# ---------------------------------------------------------------------------------------------
# the device database (devdescr/*.tcl)

TCL_SET = re.compile(r'^set\s+(TYPE|DESCRIPTION|PATHLIST|P)\s+"([^"]*)"\s*$')
TCL_PATH = re.compile(r'^lappend\s+PATHLIST\s+\[list\s+(\d+)\s+"([^"]*)"\]\s*$')
TCL_P = re.compile(r'^lappend\s+P\s+\{(.*)\}\s*$')


def parse_devdescr(path):
    """One devdescr file: {type, description, paths: [(size, url)], highlight: [raw list items]}.

    The files are tiny Tcl scripts the WebUI build sources one after another; only the statements
    they consist of are accepted, anything else fails, so an upstream change of shape is noticed
    instead of being misread."""
    text = path.read_bytes().decode("iso-8859-1")
    entry = {"type": None, "description": "", "paths": [], "highlight": []}
    for n, raw in enumerate(text.splitlines(), 1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        m = TCL_SET.match(line)
        if m:
            key, value = m.groups()
            if key == "TYPE":
                entry["type"] = value
            elif key == "DESCRIPTION":
                entry["description"] = value
            elif value != "":
                raise ExtractError(f"{path.name}:{n}: set {key} to a non-empty string")
            continue
        m = TCL_PATH.match(line)
        if m:
            entry["paths"].append((m.group(1), m.group(2)))
            continue
        m = TCL_P.match(line)
        if m:
            if "{" in m.group(1) or "}" in m.group(1):
                raise ExtractError(f"{path.name}:{n}: nested braces in a highlight entry")
            entry["highlight"].append(m.group(1))
            continue
        raise ExtractError(f"{path.name}:{n}: unexpected statement: {line}")
    if not entry["type"]:
        raise ExtractError(f"{path.name}: no TYPE")
    return entry


def tcl_word(s):
    """A Tcl list element: bare when it needs no quoting, else braced (the strings here never hold
    braces or backslashes; parse_devdescr refuses them)."""
    if s and re.fullmatch(r"[A-Za-z0-9_./:+-]+", s):
        return s
    if any(c in s for c in "{}\\"):
        raise ExtractError(f"cannot quote {s!r} as a Tcl word")
    return "{" + s + "}"


def devdb_fragment(entries):
    """The DEVDB.tcl shape (create_devdb_tcl.tcl's output) for the given entries, sorted by type."""
    entries = sorted(entries, key=lambda e: e["type"])
    dev_list = " ".join(tcl_word(e["type"]) for e in entries)
    desc = " ".join(f"{tcl_word(e['type'])} {tcl_word(e['description'])}" for e in entries)
    paths = " ".join(
        f"{tcl_word(e['type'])} {{" + " ".join(f"{{{size} {tcl_word(url)}}}" for size, url in e["paths"]) + "}"
        for e in entries)
    highlight = " ".join(
        f"{tcl_word(e['type'])} {{" + " ".join("{" + h + "}" for h in e["highlight"]) + "}"
        for e in entries)
    return (
        "#!/bin/tclsh\n"
        "# lite-addon-homebrew: the HB entries of OpenCCU-Base's device database, in the shape of DEVDB.tcl\n"
        f"set DEV_LIST [list {dev_list}]\n"
        f"array set DEV_DESCRIPTION {{{desc}}}\n"
        f"array set DEV_PATHS       {{{paths}}}\n"
        f"array set DEV_HIGHLIGHT   {{{highlight}}}\n"
    )


# ---------------------------------------------------------------------------------------------

def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def extract(source, out, repo="", ref="", commit=""):
    source = Path(source)
    out = Path(out)
    for d in (RFTYPES, IMAGES, DEVDESCR):
        if not (source / d).is_dir():
            raise ExtractError(f"{source} has no {d}")

    # --- the descriptions: the set and the stock
    hb_xml, stock_xml = [], []
    for p in sorted((source / RFTYPES).glob("*.xml")):
        (hb_xml if is_hb(p.name) else stock_xml).append(p)
    if not hb_xml:
        raise ExtractError(f"{source / RFTYPES} holds no hb-*.xml: not a tree with the HB devices")
    hb_types = {p.name: parse_description(p) for p in hb_xml}
    stock_types = {p.name: parse_description(p) for p in stock_xml}

    errors = []
    stock_ids = {}
    stock_models = {}
    for name, types in stock_types.items():
        for t in types:
            stock_ids.setdefault(t["id"], name)
            for m in model_ids(t):
                stock_models.setdefault(m, name)
            if t["id"].upper().startswith("HB-"):
                errors.append(f"{name}: a stock file declares the HB type {t['id']} (missed by the selection)")
    seen_ids = {}
    seen_match = {}
    for name, types in hb_types.items():
        for t in types:
            if not t["id"]:
                errors.append(f"{name}: a type without id")
            if t["id"] in stock_ids:
                errors.append(f"{name}: type {t['id']} is a stock type ({stock_ids[t['id']]})")
            # one type id in several files is how a description is split by firmware version
            # (hb-uni-sen-wea_e_v12.xml, ..._ge_v14.xml): what must be unique is what a type matches
            seen_ids.setdefault(t["id"], name)
            for m in model_ids(t):
                if m in stock_models:
                    errors.append(f"{name}: model id 0x{int(m):04X} of {t['id']} is a stock model id ({stock_models[m]})")
            if not model_ids(t):
                errors.append(f"{name}: type {t['id']} matches no model id")
            key = tuple(t["match"])
            if key in seen_match:
                errors.append(f"{name}: type {t['id']} matches exactly what {seen_match[key]} matches")
            seen_match.setdefault(key, f"{name}/{t['id']}")
        if b"\xa0" in (source / RFTYPES / name).read_bytes():
            errors.append(f"{name}: a non-breaking space")

    # --- the pictures
    hb_images = {}
    stock_images = set()
    for size in IMAGE_SIZES:
        d = source / IMAGES / size
        if not d.is_dir():
            raise ExtractError(f"{source} has no {IMAGES / size}")
        for p in sorted(d.iterdir()):
            if not p.is_file():
                continue
            url = f"{URL_PREFIX}{size}/{p.name}"
            if is_hb(p.name):
                hb_images[url] = p
            else:
                stock_images.add(url)

    # --- the database entries
    entries = []
    for p in sorted((source / DEVDESCR).glob("*.tcl")):
        if not is_hb(p.name):
            continue
        e = parse_devdescr(p)
        e["file"] = p.name
        entries.append(e)
    db_types = {}
    for e in entries:
        if e["type"] in db_types:
            errors.append(f"{e['file']}: type {e['type']} also in {db_types[e['type']]}")
        db_types.setdefault(e["type"], e["file"])
        for size, url in e["paths"]:
            if size not in IMAGE_SIZES:
                errors.append(f"{e['file']}: picture size {size}")
            if url not in hb_images and url not in stock_images:
                errors.append(f"{e['file']}: picture {url} is missing")
        if not e["paths"]:
            errors.append(f"{e['file']}: no picture")
    all_hb_ids = {t["id"] for types in hb_types.values() for t in types}
    for e in entries:
        if e["type"] not in all_hb_ids and e["type"] not in stock_ids:
            errors.append(f"{e['file']}: type {e['type']} has no device description")
    used = {url for e in entries for _, url in e["paths"]}
    unused = sorted(u for u in hb_images if u not in used)

    if errors:
        raise ExtractError("the HB set is not consistent:\n  " + "\n  ".join(errors))

    # --- write
    if out.exists():
        shutil.rmtree(out)
    (out / "rftypes").mkdir(parents=True)
    for p in hb_xml:
        shutil.copyfile(p, out / "rftypes" / p.name)
    for url, p in hb_images.items():
        dest = out / "img/devices" / url[len(URL_PREFIX):]
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(p, dest)
    (out / "devdb.tcl").write_bytes(devdb_fragment(entries).encode("iso-8859-1"))

    by_type = {e["type"]: e for e in entries}
    devices = []
    for name, types in sorted(hb_types.items()):
        for t in types:
            e = by_type.get(t["id"])
            devices.append({
                "type": t["id"],
                "file": name,
                "model_ids": [f"0x{int(m):04X}" if m.isdigit() else m for m in model_ids(t)],
                "description": e["description"] if e else "",
                "images": {size: url for size, url in e["paths"]} if e else {},
            })
    devices.sort(key=lambda d: (d["type"].lower(), d["file"]))
    write_json(out / "devices.json", {"format": 1, "devices": devices})

    files = {}
    for p in sorted(out.rglob("*")):
        if p.is_file() and p.name != "SOURCE.json":
            files[p.relative_to(out).as_posix()] = sha256(p)
    write_json(out / "SOURCE.json", {
        "format": 1,
        "upstream": {"repository": repo, "ref": ref, "commit": commit},
        "counts": {
            "descriptions": len(hb_xml),
            "types": len(devices),
            "images": len(hb_images),
            "devdb_entries": len(entries),
            "stock_descriptions": len(stock_xml),
            "stock_types": sum(len(t) for t in stock_types.values()),
        },
        "types_without_devdb_entry": sorted(d["type"] for d in devices if not d["images"]),
        "unused_images": unused,
        # pictures of the image's own set that HB entries reuse (served by the image itself)
        "stock_images_used": sorted(u for u in used if u not in hb_images),
        "files": files,
    })
    return json.loads((out / "SOURCE.json").read_text())


def write_json(path, data):
    path.write_text(json.dumps(data, indent=1, ensure_ascii=False, sort_keys=False) + "\n", encoding="utf-8")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--source", required=True, help="an OpenCCU-Base checkout")
    ap.add_argument("--out", required=True, help="the output directory (replaced)")
    ap.add_argument("--repo", default="")
    ap.add_argument("--ref", default="")
    ap.add_argument("--commit", default="")
    args = ap.parse_args(argv)
    try:
        info = extract(args.source, args.out, args.repo, args.ref, args.commit)
    except ExtractError as error:
        print(f"extract: {error}", file=sys.stderr)
        return 1
    c = info["counts"]
    print(f"extracted {c['descriptions']} descriptions ({c['types']} types), {c['images']} pictures, "
          f"{c['devdb_entries']} database entries from {args.ref or args.source} "
          f"(stock: {c['stock_descriptions']} descriptions, {c['stock_types']} types)")
    if info["types_without_devdb_entry"]:
        print("types without a database entry (no picture): " + " ".join(info["types_without_devdb_entry"]))
    if info["unused_images"]:
        print("pictures no entry names: " + " ".join(info["unused_images"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
