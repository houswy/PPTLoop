"""Exercise the public CLI on real, generated PPTX and PDF files with no network or office app."""

import json
import subprocess
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from xml.etree import ElementTree as ET
from zipfile import ZipFile

from PIL import Image
from pptx import Presentation
from pptx.util import Inches
from pypdf import PdfWriter
from pypdf.annotations import Link

SCRIPT = Path(__file__).resolve().parents[1] / "skills/ppt-workflow/scripts/check_pptx.py"


class Roundtrip(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.original = self.dir / "baseline.pptx"
        deck = Presentation()
        self.pages = [deck.slides.add_slide(deck.slide_layouts[6]) for _ in range(3)]
        self.deck = deck
        self.img = self.dir / "frame.png"
        Image.new("RGB", (16, 16), "blue").save(self.img)

    def run_cli(self, status, *args):
        proc = subprocess.run(
            [sys.executable, "-B", str(SCRIPT), *map(str, args), "--lang", "en"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            check=False,
        )
        self.assertEqual(proc.returncode, status, proc.stdout + proc.stderr)
        return json.loads(proc.stdout)

    def connect(self, source, destination, start=1):
        box = self.pages[source - 1].shapes.add_textbox(Inches(start), Inches(1), Inches(2), Inches(1))
        box.text = f"Go to page {destination}"
        box.click_action.target_slide = self.pages[destination - 1]

    def test_orphan_and_custom_filename(self):
        self.deck.save(self.original)
        with ZipFile(self.original) as z:
            files = {key: z.read(key) for key in z.namelist()}
        files["ppt/slides/slide4.xml"] = files["ppt/slides/slide3.xml"]
        for k in ("ppt/slides/slide1.xml", "ppt/slides/_rels/slide1.xml.rels"):
            files[k.replace("slide1", "intro")] = files.pop(k)
        for k in ("ppt/_rels/presentation.xml.rels", "[Content_Types].xml"):
            files[k] = files[k].replace(b"slides/slide1.xml", b"slides/intro.xml")
        types = ET.fromstring(files["[Content_Types].xml"])
        tag = next(c for c in types if c.get("PartName") == "/ppt/slides/slide3.xml")
        ET.SubElement(types, tag.tag, PartName="/ppt/slides/slide4.xml", ContentType=tag.get("ContentType"))
        files["[Content_Types].xml"] = ET.tostring(types)
        new = self.dir / "renamed.pptx"
        with ZipFile(new, "w") as z:
            for key, data in files.items():
                z.writestr(key, data)
        self.assertEqual(len(Presentation(new).slides), 3)
        r = self.run_cli(0, new, "--details", "--pages", "3")
        self.assertEqual(r["slides"][0]["part"], "ppt/slides/intro.xml")
        self.assertEqual(r["unlisted_slide_parts"], ["ppt/slides/slide4.xml"])

    def test_real_self_link_and_return(self):
        self.connect(3, 3)
        self.deck.save(self.original)
        r = self.run_cli(1, self.original, "--backup-pages", 3)
        self.assertIn("unreachable", r["issues"][0])
        self.connect(1, 3)
        self.deck.save(self.original)
        r = self.run_cli(1, self.original, "--backup-pages", 3)
        self.assertIn("no return", r["issues"][0])
        self.connect(3, 1, 5)
        self.deck.save(self.original)
        self.run_cli(0, self.original, "--backup-pages", 3, "--toc", 1, "--sections", 3)

    def test_missing_and_damaged_picture(self):
        self.deck.save(self.original)
        self.run_cli(1, self.original, "--require-image", 2)
        self.pages[1].shapes.add_picture(str(self.img), Inches(1), Inches(1))
        self.deck.save(self.original)
        self.run_cli(0, self.original, "--require-image", 2, "--decode-images")
        new = self.dir / "damaged.pptx"
        with ZipFile(self.original) as source, ZipFile(new, "w") as z:
            for k in source.namelist():
                z.writestr(k, b"" if k.startswith("ppt/media/") else source.read(k))
        r = self.run_cli(1, new)
        self.assertIn("empty file", r["issues"][0])

    def test_pdf_links_with_same_destinations_but_different_areas(self):
        self.connect(1, 2)
        self.connect(1, 3, 5)
        self.deck.save(self.original)
        pdf = self.dir / "copy.pdf"
        for mode in ("normal", "swapped", "moved"):
            w = PdfWriter()
            for _ in self.pages:
                w.add_blank_page(720, 540)
            for pos, target in zip((72, 360), (2, 1) if mode == "swapped" else (1, 2)):
                if mode == "moved":
                    pos += 24
                w.add_annotation(0, Link(rect=(pos, 396, pos + 144, 468), target_page_index=target))
            w.write(pdf)
            results = self.run_cli(int(mode == "swapped"), self.original, "--pdf", pdf)
            if mode == "moved":
                self.assertEqual(results["unmatched_pdf_boxes"], 2)
                self.assertTrue(results["warnings"])
                self.run_cli(1, self.original, "--pdf", pdf, "--strict-pdf-links")
            else:
                self.assertEqual(results["matched_pdf_boxes"], 2)
                self.assertEqual(len(results["issues"]), 2 if mode == "swapped" else 0)


if __name__ == "__main__":
    unittest.main()
