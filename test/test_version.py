#!/usr/bin/env python3
"""Unit tests of the version and pin rules: scripts/version.py, scripts/set-pin.py, and the notes
of scripts/diff-sets.py for a commit pin.

    python3 -m unittest test/test_version.py
"""
import importlib.util
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def load(name):
    spec = importlib.util.spec_from_file_location(name.replace("-", "_"), ROOT / "scripts" / f"{name}.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


version = load("version")
diffsets = load("diff-sets")
MERGE = "713f0116a39a0450030b8a374718cbcd8b45c909"
OTHER = "0" * 40


class NextVersion(unittest.TestCase):
    def test_the_version_is_the_tag(self):
        self.assertEqual(version.next_version("0.0.0", "3.89.14"), "3.89.14")
        self.assertEqual(version.next_version("3.89.14", "3.89.15"), "3.89.15")
        self.assertEqual(version.next_version("3.89.14.2", "3.89.15"), "3.89.15")
        self.assertEqual(version.next_version("3.89.14", "3.90.0"), "3.90.0")

    def test_the_same_tag_again_takes_a_fourth_part(self):
        self.assertEqual(version.next_version("3.89.14", "3.89.14"), "3.89.14.1")
        self.assertEqual(version.next_version("3.89.14.1", "3.89.14"), "3.89.14.2")
        self.assertEqual(version.next_version("3.89.14.9", "3.89.14"), "3.89.14.10")

    def test_refusals(self):
        for current, tag in (("0.0.0", "3.89"), ("0.0.0", "v3.89.14"), ("0.0.0", "pull/414/head"),
                             ("3.89.15", "3.89.14"), ("3.89.14.x", "3.89.14")):
            with self.subTest(current=current, tag=tag), self.assertRaises(ValueError):
                version.next_version(current, tag)


class Follows(unittest.TestCase):
    """Every new OpenCCU-Base tag is released, also with an unchanged HB set; the tag the current
    version already follows is not."""

    def test_a_new_tag_is_released(self):
        self.assertTrue(version.follows("3.89.14", "3.89.15"))
        self.assertTrue(version.follows("3.89.14.2", "3.89.15"))
        self.assertTrue(version.follows("0.0.0", "3.89.14"))

    def test_the_released_tag_is_not(self):
        self.assertFalse(version.follows("3.89.14", "3.89.14"))
        self.assertFalse(version.follows("3.89.14.1", "3.89.14"))

    def test_main(self):
        run = lambda *a: subprocess.run([sys.executable, "-I", str(ROOT / "scripts/version.py"), "follows", *a]).returncode
        self.assertEqual(run("3.89.14", "3.89.15"), 0)
        self.assertEqual(run("3.89.14", "3.89.14"), 1)


class Check(unittest.TestCase):
    TAG_PIN = {"tag": "3.89.15", "ref": "3.89.15", "commit": OTHER, "stock_ref": "3.89.15"}
    COMMIT_PIN = {"tag": "3.89.14", "ref": MERGE, "commit": MERGE, "stock_ref": "3.89.14",
                  "note": "3.89.14 plus the merge of pull request #414"}

    def test_a_tag_pin(self):
        self.assertEqual(version.check("3.89.15", self.TAG_PIN), [])
        self.assertEqual(version.check("3.89.15.1", self.TAG_PIN), [])

    def test_a_commit_pin_with_its_note(self):
        self.assertEqual(version.check("3.89.14", self.COMMIT_PIN), [])

    def test_a_commit_pin_without_note(self):
        pin = dict(self.COMMIT_PIN, note="")
        self.assertTrue(version.check("3.89.14", pin))

    def test_the_version_must_be_the_tag(self):
        for v in ("1.0.0", "3.89.14", "3.89.15.0", "3.89.16", "3.89.15-beta.0", ""):
            with self.subTest(v=v):
                self.assertTrue(version.check(v, self.TAG_PIN))

    def test_never_a_dry_run(self):
        for pin in ({"tag": None, "ref": None, "commit": None, "stock_ref": "3.89.14"},
                    dict(self.TAG_PIN, ref="pull/414/head"),
                    dict(self.TAG_PIN, ref="master"),
                    dict(self.COMMIT_PIN, commit=OTHER),
                    dict(self.TAG_PIN, commit="abc"),
                    dict(self.TAG_PIN, stock_ref="3.89.14")):
            with self.subTest(pin=pin):
                self.assertTrue(version.check(pin.get("tag") or "3.89.15", pin))

    def test_main(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "upstream.json"
            p.write_text(json.dumps(self.COMMIT_PIN))
            run = lambda *a: subprocess.run([sys.executable, "-I", str(ROOT / "scripts/version.py"), *a],
                                            capture_output=True, text=True)
            self.assertEqual(run("check", "3.89.14", str(p)).returncode, 0)
            self.assertEqual(run("check", "1.0.0", str(p)).returncode, 1)
            self.assertEqual(run("next", "3.89.14", "3.89.14").stdout.strip(), "3.89.14.1")
            self.assertEqual(run("next", "3.89.15", "3.89.14").returncode, 1)
            self.assertEqual(run("newer", "3.89.15", "3.89.14").returncode, 0)
            self.assertEqual(run("newer", "3.89.14", "3.89.14").returncode, 1)
            self.assertEqual(run("newer", "3.89.9", "3.89.14").returncode, 1)
            self.assertEqual(run("newer", "3.89.14", "").returncode, 0)


class SetPin(unittest.TestCase):
    def setUp(self):
        self.dir = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, self.dir)
        (self.dir / "addon").mkdir()
        (self.dir / "upstream.json").write_text(json.dumps(
            {"repository": "https://github.com/OpenCCU/OpenCCU-Base", "ref": None, "commit": None,
             "dry_run_ref": "pull/414/head", "stock_ref": "3.89.14"}))
        (self.dir / "addon/openccu-lite.json").write_text(json.dumps({"id": "homebrew", "version": "0.0.0"}))

    def pin(self, *args):
        subprocess.run([sys.executable, "-I", str(ROOT / "scripts/set-pin.py"), *args], cwd=self.dir, check=True)
        return (json.loads((self.dir / "upstream.json").read_text()),
                json.loads((self.dir / "addon/openccu-lite.json").read_text()))

    def test_a_commit_pin_then_a_tag_pin(self):
        u, m = self.pin("--note", "3.89.14 plus #414", "3.89.14", MERGE, "3.89.14")
        self.assertEqual(u, {"repository": "https://github.com/OpenCCU/OpenCCU-Base", "tag": "3.89.14",
                             "ref": MERGE, "commit": MERGE, "stock_ref": "3.89.14", "note": "3.89.14 plus #414"})
        self.assertEqual(m["version"], "3.89.14")
        self.assertEqual(version.check("3.89.14", u), [])
        u, m = self.pin("3.89.15", OTHER)
        self.assertEqual(u, {"repository": "https://github.com/OpenCCU/OpenCCU-Base", "tag": "3.89.15",
                             "ref": "3.89.15", "commit": OTHER, "stock_ref": "3.89.15"})
        self.assertEqual(m["version"], "3.89.14", "a pin without a version leaves the manifest alone")


class Notes(unittest.TestCase):
    def d(self, ref, old=None):
        return {"new": {"repository": "https://github.com/OpenCCU/OpenCCU-Base", "ref": ref, "commit": MERGE},
                "old": old or {}, "first": old is None, "count": 93, "added": [], "changed": [], "removed": [],
                "files": {"changed": [], "added": ["x"], "removed": []}, "bump": "minor"}

    def test_a_commit_pin_names_the_tag_it_is_on(self):
        md = diffsets.markdown(self.d(MERGE), "3.89.14")
        self.assertIn("OpenCCU-Base [3.89.14](https://github.com/OpenCCU/OpenCCU-Base/tree/3.89.14) plus the later "
                      "commits up to [`713f0116a39a`]", md)
        self.assertIn("93 device types", md)

    def test_an_unchanged_tag_says_it_follows(self):
        d = self.d("3.89.15", old={"ref": MERGE, "commit": MERGE})
        d.update(bump="none", files={"changed": [], "added": [], "removed": []})
        md = diffsets.markdown(d, "3.89.15")
        self.assertIn("- No change to the device data; follows OpenCCU-Base 3.89.15.", md)

    def test_a_tag_pin_after_a_commit_pin(self):
        md = diffsets.markdown(self.d("3.89.15", old={"ref": MERGE, "commit": MERGE}), "3.89.15")
        self.assertIn("OpenCCU-Base [3.89.15]", md)
        self.assertIn("before `713f0116a39a`.", md)


if __name__ == "__main__":
    unittest.main()
