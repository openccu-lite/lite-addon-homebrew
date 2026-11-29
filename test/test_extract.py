#!/usr/bin/env python3
"""Unit tests of scripts/extract.py on small synthetic OpenCCU-Base trees.

    python3 -m unittest discover -s test -p 'test_*.py'
"""
import importlib.util
import json
import re
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("extract", HERE.parent / "scripts" / "extract.py")
extract = importlib.util.module_from_spec(spec)
spec.loader.exec_module(extract)


def xml(types, encoding="iso-8859-1", extra=""):
    t = "".join(
        f'<type name="{tid}" id="{tid}">'
        + "".join(f'<parameter index="{i}" size="{s}"{f' cond_op="{c}"' if c else ""} const_value="{v}"/>'
                  for i, s, c, v in params)
        + "</type>"
        for tid, params in types)
    return (f'<?xml version="1.0" encoding="{encoding}"?>\n<device version="2"><supported_types>{t}'
            f'</supported_types>{extra}<channels/></device>\n').encode(encoding if encoding.lower() != "utf-8" else "utf-8")


def devdescr(typ, desc="Sensor", pics=("50", "250"), name=None, extra=""):
    name = name or typ.lower()
    lines = [
        "#!/bin/tclsh", "#Typ", f'set TYPE "{typ}"', f'set DESCRIPTION "{desc}"', 'set     PATHLIST ""',
    ]
    for size in pics:
        suffix = "_thumb" if size == "50" else ""
        lines.append(f'lappend PATHLIST [list  {size}\t"/config/img/devices/{size}/{name}{suffix}.png"]')
    lines.append('set P ""')
    if extra:
        lines.append(extra)
    return ("\n".join(lines) + "\n").encode("iso-8859-1")


class Tree:
    """A minimal OpenCCU-Base tree: one stock device, one HB device, their pictures and entries."""

    def __init__(self, root):
        self.root = Path(root)
        for d in (extract.RFTYPES, extract.DEVDESCR, extract.IMAGES / "50", extract.IMAGES / "250"):
            (self.root / d).mkdir(parents=True, exist_ok=True)
        self.put_xml("rf_s.xml", xml([("HM-LC-Sw1-Pl", [("10.0", "2.0", None, "0x0011")])]))
        self.put_picture("rf_s")
        self.put_xml("hb-uni-sen-test.xml", xml([("HB-UNI-Sen-TEST", [("9.0", "1.0", "GE", "10"), ("10.0", "2.0", None, "0xF311")])]))
        self.put_picture("hb-uni-sen-test")
        self.put_devdescr("hb-uni-sen-test.tcl", devdescr("HB-UNI-Sen-TEST", "Feuchtesensor für Töpfe"))

    def put_xml(self, name, data):
        (self.root / extract.RFTYPES / name).write_bytes(data)

    def put_picture(self, name):
        (self.root / extract.IMAGES / "50" / f"{name}_thumb.png").write_bytes(b"\x89PNG50" + name.encode())
        (self.root / extract.IMAGES / "250" / f"{name}.png").write_bytes(b"\x89PNG250" + name.encode())

    def put_devdescr(self, name, data):
        (self.root / extract.DEVDESCR / name).write_bytes(data)


class ExtractTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.tree = Tree(Path(self.tmp.name) / "src")
        self.out = Path(self.tmp.name) / "out"

    def run_extract(self):
        return extract.extract(self.tree.root, self.out, "https://example.invalid/OpenCCU-Base", "1.2.3", "abc")

    def assertRefused(self, pattern):
        with self.assertRaises(extract.ExtractError) as ctx:
            self.run_extract()
        self.assertRegex(str(ctx.exception), pattern)

    def test_takes_exactly_the_hb_set(self):
        info = self.run_extract()
        self.assertEqual(sorted(p.name for p in (self.out / "rftypes").iterdir()), ["hb-uni-sen-test.xml"])
        self.assertEqual(sorted(p.relative_to(self.out).as_posix() for p in (self.out / "img").rglob("*.png")),
                         ["img/devices/250/hb-uni-sen-test.png", "img/devices/50/hb-uni-sen-test_thumb.png"])
        self.assertEqual(info["counts"], {"descriptions": 1, "types": 1, "images": 2, "devdb_entries": 1,
                                          "stock_descriptions": 1, "stock_types": 1})
        self.assertEqual(info["upstream"], {"repository": "https://example.invalid/OpenCCU-Base", "ref": "1.2.3", "commit": "abc"})
        self.assertEqual(set(info["files"]), {"rftypes/hb-uni-sen-test.xml", "img/devices/50/hb-uni-sen-test_thumb.png",
                                              "img/devices/250/hb-uni-sen-test.png", "devdb.tcl", "devices.json"})

    def test_device_list(self):
        self.run_extract()
        devices = json.loads((self.out / "devices.json").read_text(encoding="utf-8"))["devices"]
        self.assertEqual(devices, [{
            "type": "HB-UNI-Sen-TEST", "file": "hb-uni-sen-test.xml", "model_ids": ["0xF311"],
            "description": "Feuchtesensor für Töpfe",
            "images": {"50": "/config/img/devices/50/hb-uni-sen-test_thumb.png",
                       "250": "/config/img/devices/250/hb-uni-sen-test.png"},
        }])

    def test_devdb_fragment_has_the_shape_of_devdb_tcl(self):
        self.tree.put_devdescr("hb-a.tcl", devdescr("HB-A", "Zwei Wörter", name="hb-uni-sen-test",
                                                     extra='lappend P {"1" 2 0.1 0.2 0.3 0.4 0.5}'))
        self.tree.put_xml("hb-a.xml", xml([("HB-A", [("10.0", "2.0", None, "0xF400")])]))
        self.run_extract()
        text = (self.out / "devdb.tcl").read_bytes().decode("iso-8859-1")
        self.assertIn("set DEV_LIST [list HB-A HB-UNI-Sen-TEST]", text)
        self.assertIn("HB-A {Zwei Wörter}", text)
        self.assertIn('HB-A {{"1" 2 0.1 0.2 0.3 0.4 0.5}}', text)
        # what occulited's devimg reads: DEV_PATHS, type -> {{50 path} {250 path}}
        m = re.search(r"array set DEV_PATHS\s+\{(.*)\}\n", text)
        self.assertIsNotNone(m)
        self.assertIn("HB-A {{50 /config/img/devices/50/hb-uni-sen-test_thumb.png} "
                      "{250 /config/img/devices/250/hb-uni-sen-test.png}}", m.group(1))
        self.assertEqual(text.count("{"), text.count("}"))

    def test_output_is_deterministic(self):
        self.run_extract()
        first = {p.relative_to(self.out): p.read_bytes() for p in self.out.rglob("*") if p.is_file()}
        self.run_extract()
        second = {p.relative_to(self.out): p.read_bytes() for p in self.out.rglob("*") if p.is_file()}
        self.assertEqual(first, second)

    def test_firmware_variants_of_one_type_are_fine(self):
        self.tree.put_xml("hb-uni-sen-test_e_v12.xml", xml([("HB-UNI-Sen-TEST", [("9.0", "1.0", "LT", "10"), ("10.0", "2.0", None, "0xF311")])]))
        info = self.run_extract()
        self.assertEqual(info["counts"]["types"], 2)

    def test_refuses_a_tree_without_hb_files(self):
        (self.tree.root / extract.RFTYPES / "hb-uni-sen-test.xml").unlink()
        self.assertRefused("holds no hb-")

    def test_refuses_a_missing_directory(self):
        import shutil
        shutil.rmtree(self.tree.root / extract.DEVDESCR)
        self.assertRefused("has no src/webui/www_source/config/devdescr")

    def test_refuses_malformed_xml(self):
        self.tree.put_xml("hb-bad.xml", b'<?xml version="1.0" encoding="iso-8859-1"?>\n<device><supported_types>')
        self.assertRefused("hb-bad.xml is not well-formed")

    def test_refuses_utf8_declared_but_latin1(self):
        self.tree.put_xml("hb-enc.xml", '<?xml version="1.0" encoding="UTF-8"?><device><supported_types>'
                          '<type id="HB-ENC"><parameter index="10.0" size="2.0" const_value="0xF500"/></type>'
                          '</supported_types><x>Größe</x></device>'.encode("iso-8859-1"))
        self.assertRefused("declares UTF-8 but is not")

    def test_refuses_nbsp(self):
        self.tree.put_xml("hb-nbsp.xml", xml([("HB-NBSP", [("10.0", "2.0", None, "0xF501")])], extra="<x>\xa0</x>"))
        self.assertRefused("hb-nbsp.xml: a non-breaking space")

    def test_refuses_a_stock_model_id(self):
        self.tree.put_xml("hb-clash.xml", xml([("HB-CLASH", [("10.0", "2.0", None, "17")])]))
        self.assertRefused(r"model id 0x0011 of HB-CLASH is a stock model id \(rf_s.xml\)")

    def test_refuses_a_stock_type_id(self):
        self.tree.put_xml("hb-dup.xml", xml([("HM-LC-Sw1-Pl", [("10.0", "2.0", None, "0xF502")])]))
        self.assertRefused("type HM-LC-Sw1-Pl is a stock type")

    def test_refuses_two_types_matching_the_same(self):
        self.tree.put_xml("hb-twin.xml", xml([("HB-TWIN", [("10.0", "2.0", None, "0xF311"), ("9.0", "1.0", "GE", "10")])]))
        self.assertRefused("type HB-UNI-Sen-TEST matches exactly what hb-twin.xml/HB-TWIN matches")

    def test_refuses_a_type_without_model_id(self):
        self.tree.put_xml("hb-nomodel.xml", xml([("HB-NOMODEL", [("9.0", "1.0", "GE", "1")])]))
        self.assertRefused("HB-NOMODEL matches no model id")

    def test_refuses_an_hb_type_outside_the_selection(self):
        self.tree.put_xml("rf_hidden.xml", xml([("HB-HIDDEN", [("10.0", "2.0", None, "0xF503")])]))
        self.assertRefused("a stock file declares the HB type HB-HIDDEN")

    def test_refuses_a_missing_picture(self):
        (self.tree.root / extract.IMAGES / "250" / "hb-uni-sen-test.png").unlink()
        self.assertRefused("picture /config/img/devices/250/hb-uni-sen-test.png is missing")

    def test_accepts_a_stock_picture_and_records_it(self):
        self.tree.put_devdescr("hb-uni-sen-test.tcl", devdescr("HB-UNI-Sen-TEST", name="rf_s"))
        info = self.run_extract()
        self.assertEqual(info["stock_images_used"], ["/config/img/devices/250/rf_s.png", "/config/img/devices/50/rf_s_thumb.png"])
        self.assertEqual(info["unused_images"], ["/config/img/devices/250/hb-uni-sen-test.png",
                                                 "/config/img/devices/50/hb-uni-sen-test_thumb.png"])

    def test_refuses_an_entry_without_description(self):
        self.tree.put_devdescr("hb-ghost.tcl", devdescr("HB-GHOST", name="hb-uni-sen-test"))
        self.assertRefused("type HB-GHOST has no device description")

    def test_refuses_a_doubled_entry(self):
        self.tree.put_devdescr("hb-uni-sen-test-2.tcl", devdescr("HB-UNI-Sen-TEST"))
        self.assertRefused("type HB-UNI-Sen-TEST also in hb-uni-sen-test")

    def test_refuses_an_unknown_tcl_statement(self):
        self.tree.put_devdescr("hb-odd.tcl", devdescr("HB-UNI-Sen-TEST", extra="source /etc/passwd"))
        self.assertRefused("unexpected statement: source /etc/passwd")

    def test_refuses_an_entry_without_picture(self):
        self.tree.put_devdescr("hb-uni-sen-test.tcl", devdescr("HB-UNI-Sen-TEST", pics=()))
        self.assertRefused("no picture")

    def test_main_reports_a_refusal(self):
        (self.tree.root / extract.RFTYPES / "hb-uni-sen-test.xml").unlink()
        self.assertEqual(extract.main(["--source", str(self.tree.root), "--out", str(self.out)]), 1)

    def test_main_succeeds(self):
        self.assertEqual(extract.main(["--source", str(self.tree.root), "--out", str(self.out), "--ref", "x"]), 0)


class CheckSweepTest(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location("check_rfd_sweep", HERE / "check_rfd_sweep.py")
        self.mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.mod)
        self.devices = [{"file": "hb-a.xml", "type": "HB-A"}, {"file": "hb-b.xml", "type": "HB-B"}]

    def test_all_fine(self):
        ok = {"type": None, "channels": 2, "addresses": {"device": {"MASTER": ["X:INTEGER"]}}}
        record = {"hb-a.xml/HB-A": dict(ok, type="HB-A"), "hb-b.xml/HB-B": dict(ok, type="HB-B")}
        self.assertEqual(self.mod.check(record, self.devices), [])

    def test_problems(self):
        record = {"hb-a.xml/HB-A": {"added": "fault -1"}}
        problems = self.mod.check(record, self.devices)
        self.assertEqual(len(problems), 2)
        self.assertIn("not instantiated", problems[0])
        self.assertIn("not in the sweep", problems[1])
        record = {"hb-a.xml/HB-A": {"type": "HB-X", "channels": 0, "addresses": {}},
                  "hb-b.xml/HB-B": {"type": "HB-B", "channels": 1, "addresses": {"device": {"MASTER": "fault"}}}}
        problems = self.mod.check(record, self.devices)
        self.assertEqual(problems, ["hb-a.xml/HB-A: instantiated as HB-X", "hb-a.xml/HB-A: no channels",
                                    "hb-a.xml/HB-A: no paramset description answered",
                                    "hb-b.xml/HB-B: no paramset description answered"])


if __name__ == "__main__":
    unittest.main()
