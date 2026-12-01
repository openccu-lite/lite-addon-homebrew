#!/usr/bin/env python3
"""Checks of a built package (scripts/build.sh): what the system installs.

    PACKAGE=dist/homebrew-3.89.14.tar.gz UPSTREAM=build/upstream python3 -m unittest test/test_package.py

PACKAGE defaults to the only dist/homebrew-*.tar.gz, UPSTREAM (the OpenCCU-Base checkout the set was
extracted from, for the stock pictures and descriptions) to build/upstream. Without a package the
tests are skipped.
"""
import glob
import hashlib
import io
import json
import os
import re
import tarfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DECLARATION = re.compile(rb'^<\?xml[^>]*encoding="([^"]+)"', re.IGNORECASE)
# The manifest key of occulited task 200 (declared device data). Its name and shape are that task's;
# until it lands, this constant and addon/openccu-lite.json are the only places that name it.
DEVICES_KEY = "devices"


def find_package():
    p = os.environ.get("PACKAGE")
    if p:
        return Path(p)
    found = sorted(glob.glob(str(ROOT / "dist" / "homebrew-*.tar.gz")))
    return Path(found[0]) if len(found) == 1 else None


PACKAGE = find_package()
UPSTREAM = Path(os.environ.get("UPSTREAM", ROOT / "build" / "upstream"))


@unittest.skipIf(PACKAGE is None or not PACKAGE.is_file(), "no package built (scripts/pipeline.sh)")
class PackageTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.raw = PACKAGE.read_bytes()
        cls.tar = tarfile.open(fileobj=io.BytesIO(cls.raw), mode="r:gz")
        cls.members = {m.name.removeprefix("./"): m for m in cls.tar.getmembers() if m.name not in (".", "./")}
        cls.manifest = json.loads(cls.read("openccu-lite.json"))
        cls.source = json.loads(cls.read("homebrew/SOURCE.json"))
        cls.devices = json.loads(cls.read("homebrew/devices.json"))["devices"]
        cls.version = re.fullmatch(r"homebrew-(.+)\.tar\.gz", PACKAGE.name).group(1)

    @classmethod
    def read(cls, name):
        return cls.tar.extractfile(cls.members[name]).read()

    def files(self, prefix):
        return sorted(n for n, m in self.members.items() if m.isfile() and n.startswith(prefix))

    # --- the archive

    def test_sha256_file(self):
        side = PACKAGE.with_name(PACKAGE.name + ".sha256")
        self.assertTrue(side.is_file(), f"{side.name} missing")
        digest, name = side.read_text().split()
        self.assertEqual(name, PACKAGE.name)
        self.assertEqual(digest, hashlib.sha256(self.raw).hexdigest())

    def test_entries_are_plain_and_owned_by_root(self):
        for name, m in self.members.items():
            with self.subTest(name=name):
                self.assertTrue(m.isfile() or m.isdir(), "only files and directories")
                self.assertEqual((m.uid, m.gid), (0, 0))
                self.assertRegex(name, r"^[A-Za-z0-9_./@+-]+$", "a name buildroot's and busybox' tar handle")
                self.assertFalse(name.startswith("/") or ".." in name.split("/"))

    def test_scripts_are_executable_and_nothing_else(self):
        for name, m in self.members.items():
            if not m.isfile():
                continue
            with self.subTest(name=name):
                if name in ("update_script", "homebrew/rc.d"):
                    self.assertEqual(m.mode & 0o777, 0o755)
                else:
                    self.assertEqual(m.mode & 0o777, 0o644)

    def test_no_binaries(self):
        """One package for every architecture: no ELF file in it."""
        for name in self.files(""):
            with self.subTest(name=name):
                self.assertNotEqual(self.read(name)[:4], b"\x7fELF")

    def test_layout(self):
        top = {n.split("/")[0] for n in self.members}
        self.assertEqual(top, {"update_script", "openccu-lite.json", "homebrew"})
        for name in ("homebrew/rc.d", "homebrew/versions", "homebrew/www/icon.svg", "homebrew/devdb.tcl",
                     "homebrew/devices.json", "homebrew/SOURCE.json", "homebrew/NOTICE.md",
                     "homebrew/LICENSES/Apache-2.0.txt", "homebrew/LICENSES/MIT.txt"):
            self.assertIn(name, self.members)

    # --- the manifest

    def test_manifest(self):
        m = self.manifest
        self.assertEqual(m["format"], 1)
        self.assertEqual(m["id"], "homebrew")
        self.assertEqual(m["version"], self.version)
        self.assertEqual(self.read("homebrew/versions").decode(), f"VERSION_ADDON={self.version}\n")
        self.assertEqual(m["release"]["github"], "openccu-lite/lite-addon-homebrew")
        self.assertEqual(m["release"]["fallback_asset"].replace("{version}", self.version), PACKAGE.name)
        self.assertNotIn("asset", m["release"], "no per-architecture asset: one package for all")
        self.assertEqual(m["runtime"], {}, "confined and no process")
        self.assertNotIn("rega", m.get("requires", {}))
        self.assertIn(m["ui"]["icon"], self.members)
        for lang in ("de", "en"):
            self.assertLessEqual(len(m["summary"][lang]), 80)
            self.assertTrue(m["description"][lang])

    def test_manifest_devices_block_points_into_the_package(self):
        d = self.manifest[DEVICES_KEY]
        self.assertEqual(set(d), {"rftypes", "images", "devdb"})
        self.assertEqual(self.files(d["rftypes"] + "/"), sorted(f"{d['rftypes']}/{p.split('/')[-1]}" for p in self.source["files"] if p.startswith("rftypes/")))
        for size in ("50", "250"):
            self.assertTrue(self.files(f"{d['images']}/{size}/"))
        self.assertIn(d["devdb"], self.members)

    def test_rc_d_name_is_the_id(self):
        script = self.read("update_script").decode()
        self.assertIn(f"ADDON={self.manifest['id']}\n", script)
        self.assertIn("ln -sf $ADDON_DIR/rc.d $CONF_DIR/rc.d/$ADDON", script)

    # --- the data

    def test_files_match_source_json(self):
        """Every data file is the one the extractor recorded, and nothing else is there."""
        recorded = self.source["files"]
        have = {n.removeprefix("homebrew/"): hashlib.sha256(self.read(n)).hexdigest()
                for n in self.files("homebrew/")
                if n.startswith(("homebrew/rftypes/", "homebrew/img/")) or n in ("homebrew/devdb.tcl", "homebrew/devices.json")}
        self.assertEqual(have, recorded)

    def test_descriptions_well_formed_in_their_encoding(self):
        names = self.files("homebrew/rftypes/")
        self.assertTrue(names)
        for name in names:
            with self.subTest(file=name):
                self.assertRegex(name.split("/")[-1], r"^hb[-_][a-z0-9_.-]+\.xml$")
                data = self.read(name)
                m = DECLARATION.match(data)
                self.assertIsNotNone(m, "an XML declaration with its encoding")
                enc = m.group(1).decode().lower()
                self.assertIn(enc, ("iso-8859-1", "utf-8"))
                data.decode(enc)
                self.assertNotIn(b"\xa0", data, "no non-breaking space")
                root = ET.fromstring(data)
                self.assertEqual(root.tag, "device")
                self.assertTrue(list(root.iter("type")))

    def types(self, data):
        for t in ET.fromstring(data).iter("type"):
            match = tuple(sorted((p.get("index"), p.get("size"), p.get("cond_op", "EQ"), str(int(p.get("const_value"), 0)))
                                 for p in t.findall("parameter")))
            models = {v for i, _, _, v in match if i in ("10.0", "10")}
            yield t.get("id"), match, models

    def test_type_ids_unique_and_no_stock_collision(self):
        seen = {}
        ids = set()
        models = set()
        for name in self.files("homebrew/rftypes/"):
            for tid, match, mids in self.types(self.read(name)):
                with self.subTest(file=name, type=tid):
                    self.assertTrue(tid.upper().startswith("HB"), "an HB type")
                    self.assertTrue(mids, "a model id")
                    self.assertNotIn(match, seen, f"matches what {seen.get(match)} matches")
                    seen[match] = f"{name}/{tid}"
                    ids.add(tid)
                    models |= mids
        stock = UPSTREAM / "src/devicetypes/rftypes"
        if not stock.is_dir():
            self.skipTest(f"no stock descriptions at {stock}")
        n = 0
        for p in sorted(stock.glob("*.xml")):
            if re.match(r"^hb[-_]", p.name, re.IGNORECASE):
                continue
            for tid, _, mids in self.types(p.read_bytes()):
                n += 1
                with self.subTest(stock=p.name, type=tid):
                    self.assertNotIn(tid, ids)
                    self.assertFalse(mids & models, f"model ids {sorted(mids & models)}")
        self.assertGreater(n, 100, "the stock set was read")

    def test_every_picture_is_present(self):
        """Every picture a database entry names is in the package or one of the image's own."""
        devdb = self.read("homebrew/devdb.tcl").decode("iso-8859-1")
        urls = set(re.findall(r"\{(?:50|250) (/config/img/devices/[^ {}]+)\}", devdb))
        self.assertTrue(urls)
        stock_used = set(self.source["stock_images_used"])
        stock_dir = UPSTREAM / "src/webui/www/config/img/devices"
        for url in sorted(urls):
            with self.subTest(picture=url):
                if url in stock_used:
                    if stock_dir.is_dir():
                        self.assertTrue((stock_dir / url.removeprefix("/config/img/devices/")).is_file())
                else:
                    self.assertIn("homebrew/img/devices/" + url.removeprefix("/config/img/devices/"), self.members)
        for d in self.devices:
            with self.subTest(type=d["type"]):
                self.assertEqual(set(d["images"]), {"50", "250"}, "both sizes")
                self.assertTrue(set(d["images"].values()) <= urls)

    def test_pictures_are_png(self):
        for name in self.files("homebrew/img/"):
            with self.subTest(picture=name):
                self.assertTrue(name.endswith(".png"))
                self.assertEqual(self.read(name)[:8], b"\x89PNG\r\n\x1a\n")

    def test_devdb_shape(self):
        devdb = self.read("homebrew/devdb.tcl").decode("iso-8859-1")
        for key in ("set DEV_LIST [list ", "array set DEV_DESCRIPTION {", "array set DEV_PATHS       {",
                    "array set DEV_HIGHLIGHT   {"):
            self.assertIn(key, devdb)
        self.assertEqual(devdb.count("{"), devdb.count("}"))
        listed = set(re.search(r"set DEV_LIST \[list ([^\]]*)\]", devdb).group(1).split())
        self.assertEqual(listed, {d["type"] for d in self.devices})

    # --- licences and attribution

    def test_licences_and_attribution(self):
        notice = self.read("homebrew/NOTICE.md").decode()
        self.assertIn("Apache License", self.read("homebrew/LICENSES/Apache-2.0.txt").decode())
        self.assertIn("Version 2.0", self.read("homebrew/LICENSES/Apache-2.0.txt").decode())
        self.assertIn("MIT License", self.read("homebrew/LICENSES/MIT.txt").decode())
        for must in ("Apache License 2.0", "https://icons8.com", "https://icons8.com/license", "popcic",
                     "https://www.flaticon.com", "KNX-UF iconset", "CC BY-SA 3.0 DE",
                     "https://creativecommons.org/licenses/by-sa/3.0/de/", "jp112sdl", "OpenCCU-Base",
                     "stan23", "SteMaker", "trilu2000", "CC BY-NC-SA 4.0"):
            with self.subTest(must=must):
                self.assertIn(must, notice)
        self.assertIn("Apache-2.0", self.manifest["licence"])

    def test_source_names_its_origin(self):
        up = self.source["upstream"]
        self.assertTrue(up["repository"].startswith("https://github.com/"))
        self.assertTrue(up["ref"])
        self.assertRegex(up["commit"], r"^[0-9a-f]{40}$")
        c = self.source["counts"]
        self.assertEqual(c["descriptions"], len(self.files("homebrew/rftypes/")))
        self.assertEqual(c["types"], len(self.devices))
        self.assertEqual(c["images"], len(self.files("homebrew/img/")))


class ManifestSchemaTest(unittest.TestCase):
    """The committed manifest against occulited's manifest.schema.json (SCHEMA=<path>; CI downloads it).
    The schema is strict and does not know the device-data key before occulited task 200 lands: while
    it does not, that key is checked by PackageTest and left out here."""

    def test_schema(self):
        try:
            import jsonschema
        except ImportError:
            self.skipTest("jsonschema is not installed")
        path = os.environ.get("SCHEMA")
        if not path or not Path(path).is_file():
            self.skipTest("SCHEMA names no schema file")
        schema = json.loads(Path(path).read_text(encoding="utf-8"))
        manifest = json.loads((ROOT / "addon/openccu-lite.json").read_text(encoding="utf-8"))
        if DEVICES_KEY not in schema.get("properties", {}):
            manifest.pop(DEVICES_KEY, None)
        jsonschema.validate(manifest, schema)


if __name__ == "__main__":
    unittest.main()
