#!/usr/bin/env python3
"""Regression tests using in-memory XML fixtures. No project files or Office installation required."""
from io import BytesIO
from pathlib import Path
import sys
import unittest
from zipfile import ZipFile
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parent))
from check_pptx import R, inspect, compare_rows, compare_rects, check_book_values

NS = R[1:-1]


def package(parts):
    stream = BytesIO()
    with ZipFile(stream, "w") as z:
        for name, data in parts.items():
            z.writestr(name, data)
    stream.seek(0)
    return stream


def relationships(records):
    return "<Relationships>" + "".join(
        f'<Relationship Id="{rid}" Type="urn:demo/{kind}" Target="{target}"/>'
        for rid, kind, target in records) + "</Relationships>"


def fixture(number="8", heading="Cost", swap=False, preview=b"first", crop=0):
    # A minimal XML subset exercises the parser without creating a deliverable.
    targets = ("next", "last") if not swap else ("last", "next")
    buttons = "".join(
        f'<sp><nvSpPr><cNvPr id="{i+1}"><hlinkClick r:id="{target}"/></cNvPr></nvSpPr>'
        f'<spPr><xfrm><off x="{i*500}" y="0"/><ext cx="450" cy="100"/></xfrm></spPr></sp>'
        for i, target in enumerate(targets))
    slide = f"""<sld xmlns:r="{NS}"><spTree>{buttons}
    <graphicFrame><tbl><tr><tc><txBody><p><t>{heading}</t></p></txBody></tc>
    <tc><txBody><p><t>{number}</t></p></txBody></tc></tr></tbl></graphicFrame>
    <Fallback><pic><nvPicPr><cNvPr id="11"/></nvPicPr><blipFill>
    <blip r:embed="img"/><srcRect l="{crop}"/></blipFill></pic></Fallback>
    </spTree></sld>"""
    return package({
        "ppt/presentation.xml":f'<presentation xmlns:r="{NS}"><sldIdLst><sldId r:id="a"/>'
                               '<sldId r:id="c"/><sldId r:id="b"/></sldIdLst>'
                               '<sldSz cx="1000" cy="500"/></presentation>',
        "ppt/_rels/presentation.xml.rels":relationships([(x,"slide",f"slides/{x}.xml") for x in "abc"]),
        "ppt/slides/a.xml":slide, "ppt/slides/b.xml":"<sld/>", "ppt/slides/c.xml":"<sld/>",
        "ppt/slides/_rels/a.xml.rels":relationships([
            ("img","image","../media/preview.png"),("next","slide","c.xml"),("last","slide","b.xml")]),
        "ppt/media/preview.png":preview})


class CheckTests(unittest.TestCase):
    def rows(self, **kw):
        rows, issues = inspect(fixture(**kw))
        self.assertEqual(issues, [])
        return rows

    def test_same_file(self):
        self.assertEqual(compare_rows(self.rows(), self.rows()), [])

    def test_changed_cell(self):
        for old, new in (("8","18"),("8%","8"),("2","−2"),("30","")):
            with self.subTest(old=old,new=new):
                errors = compare_rows(self.rows(number=old), self.rows(number=new))
                self.assertTrue(any("第1行第2列" in msg for msg in errors))

    def test_translation_and_strict_mode(self):
        old, new = self.rows(), self.rows(heading="费用")
        self.assertEqual(compare_rows(old, new), [])
        self.assertEqual(len(compare_rows(old, new, same_text=True)), 1)

    def test_swapped_buttons(self):
        old, new = self.rows(), self.rows(swap=True)
        self.assertEqual(old[0]["jumps"],new[0]["jumps"])
        self.assertEqual(old[0]["link_map"]["对象1链接1"],2)
        self.assertEqual(len(compare_rows(old,new)),2)

    def test_wrong_image_or_crop(self):
        for change in ({"preview":b"second"}, {"crop":1000}):
            self.assertEqual(len(compare_rows(self.rows(),self.rows(**change))),1)

    def test_hotspot_match(self):
        row = self.rows()[0]
        wrong = [([0,0,.45,.2],3),([.5,0,.95,.2],2)]
        self.assertEqual(len(compare_rects(row,wrong)),2)
        self.assertEqual(row['matched_pdf_boxes'],2)

    def test_workbook_and_cache(self):
        chart = ET.fromstring("""<chart><ser><val><numRef><f>'Sheet 1'!$B$2:$B$3</f>
            <numCache><pt idx="1"><v>42</v></pt></numCache></numRef></val></ser></chart>""")
        for number, expected in (("42.0",0),("12",1)):
            book = package({
                'xl/workbook.xml':f'<book xmlns:r="{NS}"><sheet name="Sheet 1" r:id="s"/></book>',
                'xl/_rels/workbook.xml.rels':relationships([("s","worksheet","worksheets/x.xml")]),
                'xl/worksheets/x.xml':f'<sheet><c r="B3"><v>{number}</v></c></sheet>'})
            with ZipFile(package({"book.xlsx":book.getvalue()})) as z:
                self.assertEqual(len(check_book_values(z,"book.xlsx",chart,1)),expected)


if __name__ == "__main__":
    unittest.main()
