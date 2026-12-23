#!/usr/bin/env python3
"""Regression tests using in-memory XML fixtures. No project files or Office installation required."""

import base64
import json
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from importlib.util import find_spec
from io import BytesIO
from pathlib import Path
from zipfile import ZipFile

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_pptx as ck
from check_pptx import R, check_book_values, compare_rects, compare_rows, inspect

NS = R[1:-1]
PNG = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII="
)


def package(parts):
    stream = BytesIO()
    with ZipFile(stream, "w") as z:
        for name, data in parts.items():
            z.writestr(name, data)
    stream.seek(0)
    return stream


def relationships(records):
    return (
        "<Relationships>"
        + "".join(
            f'<Relationship Id="{rid}" Type="urn:demo/{kind}" Target="{target}"/>'
            for rid, kind, target in records
        )
        + "</Relationships>"
    )


def fixture(number="8", heading="Cost", swap=False, preview=PNG, crop=0):
    # A minimal XML subset exercises the parser without creating a deliverable.
    targets = ("next", "last") if not swap else ("last", "next")
    buttons = "".join(
        f'<sp><nvSpPr><cNvPr id="{i + 1}"><hlinkClick r:id="{target}"/></cNvPr></nvSpPr>'
        f'<spPr><xfrm><off x="{i * 500}" y="0"/><ext cx="450" cy="100"/></xfrm></spPr></sp>'
        for i, target in enumerate(targets)
    )
    slide = f"""<sld xmlns:r="{NS}"><spTree>{buttons}
    <graphicFrame><tbl><tr><tc><txBody><p><t>{heading}</t></p></txBody></tc>
    <tc><txBody><p><t>{number}</t></p></txBody></tc></tr></tbl></graphicFrame>
    <Fallback><pic><nvPicPr><cNvPr id="11"/></nvPicPr><blipFill>
    <blip r:embed="img"/><srcRect l="{crop}"/></blipFill></pic></Fallback>
    </spTree></sld>"""
    return package(
        {
            "ppt/presentation.xml": f'<presentation xmlns:r="{NS}"><sldIdLst><sldId r:id="a"/>'
            '<sldId r:id="c"/><sldId r:id="b"/></sldIdLst>'
            '<sldSz cx="1000" cy="500"/></presentation>',
            "ppt/_rels/presentation.xml.rels": relationships(
                [(x, "slide", f"slides/{x}.xml") for x in "abc"]
            ),
            "ppt/slides/a.xml": slide,
            "ppt/slides/b.xml": "<sld/>",
            "ppt/slides/c.xml": "<sld/>",
            "ppt/slides/_rels/a.xml.rels": relationships(
                [
                    ("img", "image", "../media/preview.png"),
                    ("next", "slide", "c.xml"),
                    ("last", "slide", "b.xml"),
                ]
            ),
            "ppt/media/preview.png": preview,
        }
    )


class CheckTests(unittest.TestCase):
    def rows(self, **kw):
        rows, issues = inspect(fixture(**kw))
        self.assertEqual(issues, [])
        return rows

    def test_same_file(self):
        self.assertEqual(compare_rows(self.rows(), self.rows()), [])

    def test_changed_cell(self):
        for old, new in (("8", "18"), ("8%", "8"), ("2", "−2"), ("30", "")):
            with self.subTest(old=old, new=new):
                errors = compare_rows(self.rows(number=old), self.rows(number=new))
                self.assertTrue(any("第1行第2列" in msg for msg in errors))

    def test_translation_and_strict_mode(self):
        old, new = self.rows(), self.rows(heading="费用")
        self.assertEqual(compare_rows(old, new), [])
        self.assertEqual(len(compare_rows(old, new, same_text=True)), 1)

    def test_swapped_buttons(self):
        old, new = self.rows(), self.rows(swap=True)
        self.assertEqual(old[0]["jumps"], new[0]["jumps"])
        self.assertEqual(old[0]["link_map"]["对象1链接1"], 2)
        self.assertEqual(len(compare_rows(old, new)), 2)

    def test_wrong_image_or_crop(self):
        for change in ({"preview": b"second"}, {"crop": 1000}):
            self.assertEqual(len(compare_rows(self.rows(), inspect(fixture(**change))[0])), 1)

    def test_hotspot_match(self):
        row = self.rows()[0]
        wrong = [([0, 0, 0.45, 0.2], 3), ([0.5, 0, 0.95, 0.2], 2)]
        self.assertEqual(len(compare_rects(row, wrong)), 2)
        self.assertEqual(row["matched_pdf_boxes"], 2)

    def test_workbook_and_cache(self):
        chart = ET.fromstring("""<chart><ser><val><numRef><f>'Sheet 1'!$B$2:$B$3</f>
            <numCache><pt idx="1"><v>42</v></pt></numCache></numRef></val></ser></chart>""")
        for number, expected in (("42.0", 0), ("12", 1)):
            book = package(
                {
                    "xl/workbook.xml": f'<book xmlns:r="{NS}"><sheet name="Sheet 1" r:id="s"/></book>',
                    "xl/_rels/workbook.xml.rels": relationships([("s", "worksheet", "worksheets/x.xml")]),
                    "xl/worksheets/x.xml": f'<sheet><c r="B3"><v>{number}</v></c></sheet>',
                }
            )
            with ZipFile(package({"book.xlsx": book.getvalue()})) as z:
                self.assertEqual(len(check_book_values(z, "book.xlsx", chart, 1)), expected)


def patched(changes=None, **options):
    with ZipFile(fixture(**options)) as z:
        parts = {key: z.read(key) for key in z.namelist()}
    for k, value in (changes or {}).items():
        if value is None:
            del parts[k]
        else:
            parts[k] = value(parts[k]) if callable(value) else value
    return package(parts)


class StructureTests(unittest.TestCase):
    REL = "ppt/_rels/presentation.xml.rels"

    def test_count_ignores_orphan_and_includes_hidden_named_part(self):
        stream = patched({"ppt/slides/slide8.xml": "<sld/>", "ppt/slides/c.xml": '<sld show="0"/>'})
        rows, issues = inspect(stream)
        self.assertEqual(len(rows), 3)
        self.assertEqual(rows[1]["part"], "ppt/slides/c.xml")
        self.assertEqual(rows[1]["hidden"], True)
        self.assertFalse(issues)

    def test_bad_manifest(self):
        for changes in [
            {self.REL: lambda b: b.replace(b'/slide"', b'/slideLayout"', 1)},
            {self.REL: lambda b: b.replace(b'"slides/b.xml"', b'"slides/c.xml"')},
            {self.REL: lambda b: b.replace(b'Id="a"', b'Id="c"')},
            {self.REL: lambda b: b.replace(b'Id="a"', b'Id="unknown"')},
            {"ppt/slides/c.xml": None},
            {"ppt/slides/c.xml": "<sldLayout/>"},
        ]:
            with self.subTest(keys=list(changes)), self.assertRaises(ValueError):
                inspect(patched(changes))

    def test_embedded_media(self):
        for content in [b"", b"not a PNG", PNG[:-12], PNG[:45] + b"!" + PNG[46:]]:
            with self.subTest(size=len(content)):
                self.assertTrue(inspect(fixture(preview=content))[1])
        self.assertFalse(inspect(fixture())[1])

    def test_missing_picture_relationship_and_file(self):
        for changes in [
            {"ppt/media/preview.png": None},
            {"ppt/slides/a.xml": lambda b: b.replace(b'<blip r:embed="img"/>', b"")},
            {"ppt/slides/a.xml": lambda b: b.replace(b'r:embed="img"', b"")},
            {"ppt/slides/_rels/a.xml.rels": lambda b: b.replace(b'/image"', b'/audio"')},
        ]:
            with self.subTest(parts=list(changes)):
                self.assertTrue(inspect(patched(changes))[1])

    def test_required_picture_ignores_chart_fallback(self):
        self.assertTrue(ck.required_pictures(inspect(fixture())[0], [(1, 1)]))
        raw = patched({"ppt/slides/a.xml": lambda b: b.replace(b"Fallback", b"grpSp")})
        rows, _ = inspect(raw)
        self.assertEqual(ck.required_pictures(rows, [(1, 1)]), [])
        self.assertTrue(ck.required_pictures(rows, [(1, 2)]))
        self.assertTrue(ck.required_pictures(rows, [(5, 1)]))


class NavigationTests(unittest.TestCase):
    def test_backup_paths(self):
        for links, ok in [
            ([[], [], []], False),
            ([[3], [], [1]], True),
            ([[3], [], []], False),
            ([[], [], [3]], False),
            ([[3], [], [3]], False),
            ([[3], [], [1, 3]], True),
        ]:
            with self.subTest(links=links):
                self.assertEqual(not ck.navigation(links, backups=[3]), ok)

    def test_isolated_cycle_and_indirect_return(self):
        self.assertTrue(ck.navigation([[], [3], [2]], backups=[2, 3]))
        self.assertFalse(ck.navigation([[2], [3], [1]], backups=[2, 3]))

    def test_toc_section_requirements(self):
        self.assertFalse(ck.navigation([[], [3, 4], [2], [3]], toc=2, sections=[3, 4]))
        self.assertTrue(ck.navigation([[], [3], [2], [2]], toc=2, sections=[3, 4]))
        self.assertTrue(ck.navigation([[], [3, 4], [2], []], toc=2, sections=[3, 4]))
        self.assertTrue(ck.navigation([[], [3], [2]], toc=2, sections=[4]))

    def test_self_links_and_reachability_are_optional(self):
        self.assertTrue(ck.navigation([[1], [], []], check_self=True))
        self.assertFalse(ck.navigation([[1, 2], [], []], check_self=True))
        self.assertFalse(ck.navigation([[], [], []]))
        self.assertTrue(ck.navigation([[2], [1], []], nav_from=1))
        self.assertFalse(ck.navigation([[2], [3], [1]], nav_from=1))


def inherited(master=False, ambiguous=False, rotated=False):
    def shape(idx, pos):
        return (
            f'<sp><nvSpPr><cNvPr id="{idx}"/><nvPr><ph type="body" idx="{idx}"/>'
            f"</nvPr></nvSpPr><spPr>{pos}</spPr></sp>"
        )

    def rel(kind, dest):
        return relationships([("l", kind, dest)])

    def strip_pos(b):
        s = ET.fromstring(b)
        for i, sp in enumerate(s.findall("./spTree/sp"), 1):
            props = ET.SubElement(sp.find("nvSpPr"), "nvPr")
            ET.SubElement(props, "ph", idx=str(i), type="body")
            sp.find("spPr").clear()
        return ET.tostring(s)

    def add_rel(b):
        root = ET.fromstring(b)
        root.append(ET.fromstring(rel("slideLayout", "../slideLayouts/x.xml"))[0])
        return ET.tostring(root)

    pos = '<xfrm><off x="0" y="0"/><ext cx="450" cy="100"/></xfrm>'
    if rotated:
        pos = pos.replace("<xfrm>", '<xfrm rot="5400000">')
    slot = shape(1, "" if master else pos)
    layout = "<sldLayout><cSld><spTree>" + slot * (2 if ambiguous else 1) + "</spTree></cSld></sldLayout>"
    return patched(
        {
            "ppt/slides/a.xml": strip_pos,
            "ppt/slides/_rels/a.xml.rels": add_rel,
            "ppt/slideLayouts/x.xml": layout,
            "ppt/slideLayouts/_rels/x.xml.rels": rel("slideMaster", "../slideMasters/m.xml"),
            "ppt/slideMasters/m.xml": "<sldMaster><cSld><spTree>"
            + shape(7, pos)
            + "</spTree></cSld></sldMaster>",
        }
    )


class InheritedLinks(unittest.TestCase):
    def test_slide_layout_and_master(self):
        for source in (inherited(), inherited(master=True)):
            row = inspect(source)[0][0]
            self.assertEqual(row["link_boxes"]["对象1链接1"], [0, 0, 0.45, 0.2])
            self.assertIsNone(row["link_boxes"]["对象2链接1"])
            self.assertTrue(compare_rects(row, [([0, 0, 0.45, 0.2], 3)]))
            self.assertEqual(row["matched_pdf_boxes"], 1)

    def test_do_not_guess_when_ambiguous_or_rotated(self):
        for stream in (inherited(ambiguous=True), inherited(rotated=True)):
            row = inspect(stream)[0][0]
            self.assertIsNone(row["link_boxes"]["对象1链接1"])

    def test_one_pdf_link_cannot_cover_two_objects(self):
        row = inspect(fixture())[0][0]
        row["link_boxes"]["对象2链接1"] = [0, 0, 0.45, 0.2]
        compare_rects(row, [([0, 0, 0.45, 0.2], 2)])
        self.assertEqual(row["matched_pdf_boxes"], 0)


class CommandLineTests(unittest.TestCase):
    def invoke(self, stream, *args):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample.pptx"
            p.write_bytes(stream.getvalue())
            proc = subprocess.run(
                [sys.executable, "-B", ck.__file__, str(p), *args],
                text=True,
                capture_output=True,
                check=False,
                encoding="utf-8",
            )
            return proc.returncode, json.loads(proc.stdout)

    def test_reports_in_two_languages(self):
        for lang, word in [("en", "image"), ("zh", "图片")]:
            status, data = self.invoke(fixture(preview=b""), "--lang", lang)
            self.assertEqual(status, 1)
            self.assertIn(word, str(data["issues"]).lower())

    def test_bad_manifest_is_an_input_error(self):
        status, data = self.invoke(patched({"ppt/slides/c.xml": None}), "--lang", "en")
        self.assertEqual(status, 2)
        self.assertIn("c.xml", data["error"])

    def test_default_count_and_orphan_report(self):
        status, data = self.invoke(patched({"ppt/slides/slide4.xml": "<sld/>"}), "--details", "--pages", "3")
        self.assertEqual(status, 0)
        self.assertEqual(data["unlisted_slide_parts"], ["ppt/slides/slide4.xml"])
        self.assertEqual(data["internal_jumps"], 2)
        status, data = self.invoke(fixture(), "--require-image", "1:1")
        self.assertEqual(status, 1)

    def test_optional_decode(self):
        if find_spec("PIL") is None:
            self.skipTest("Requires Pillow")
        self.assertEqual(self.invoke(fixture(), "--decode-images")[0], 0)


if __name__ == "__main__":
    unittest.main()
