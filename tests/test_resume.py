import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from zipfile import ZipFile

from docx import Document

from asu_resume import load, render
from asu_resume.__main__ import export_pdf, main
from asu_resume.config import ICONS

MINIMAL = """
[profile]
name = "示例"
[[sections]]
title = "技能"
[[sections.items]]
bullets = ["语言：熟悉 **Go** 和 Java。"]
"""


class ResumeTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.source = self.root / "测试.toml"

    def parse(self, content):
        self.source.write_text(content, encoding="utf-8")
        return load(self.source)

    def test_minimal(self):
        doc = render(self.parse(MINIMAL))
        self.assertEqual(
            [p.text for p in doc.paragraphs],
            ["示例", "技能", "语言：熟悉 Go 和 Java。"],
        )
        self.assertTrue(doc.paragraphs[-1].runs[2].bold)
        self.assertEqual(round(doc.sections[0].page_width.mm), 210)

    def test_example_end_to_end(self):
        with redirect_stdout(io.StringIO()):
            main(["init", str(self.source)])
            main(["build", str(self.source), "--out-dir", str(self.root)])
        file = self.source.with_suffix(".docx")
        doc = Document(file)
        self.assertGreater(len(doc.inline_shapes), 6)
        self.assertEqual(doc.core_properties.title, "Zhiyuan Chen · Resume")
        self.assertEqual(
            [p.text for p in doc.paragraphs if p.style.name == "Resume Section"],
            ["Experience", "Open Source Contributions", "Technical Skills"],
        )
        with ZipFile(file) as archive:
            xml = archive.read("word/document.xml").decode()
            self.assertIn("Parcelkit", xml)
            self.assertIn("   |   Go SDK<", xml)
            self.assertIn("   |   Go SDK Maintainer<", xml)
            self.assertIn(
                "https://example.org/parcelkit",
                archive.read("word/_rels/document.xml.rels").decode(),
            )

    def test_no_overwrite(self):
        self.source.write_text("untouched")
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            main(["init", str(self.source)])
        self.assertEqual(self.source.read_text(), "untouched")

    def test_relative_logo(self):
        logo = self.root / "local.png"
        logo.write_bytes((ICONS / "box.png").read_bytes())
        doc = render(
            self.parse(MINIMAL + 'type="project"\nname="Sample"\nlogo="local.png"')
        )
        self.assertEqual(len(doc.inline_shapes), 1)
        self.assertNotIn("|", doc.paragraphs[2].text)

    def test_validation(self):
        for extra in (
            'type="unknown"',
            'date="2026"',
            'type="job"',
            'type="project"\nname="Demo"\nurl="example.org"',
            'type="job"\nname="Demo"\nlogo="missing.png"',
            '[theme]\naccent="bad"',
            "[theme]\nsize=14\nline=10",
        ):
            with self.subTest(extra=extra), self.assertRaises(ValueError):
                self.parse(MINIMAL + extra)

    @patch("asu_resume.__main__.subprocess.run")
    @patch.dict("os.environ", {"SOFFICE": "soffice"})
    def test_stale_pdf_does_not_mask_failed_export(self, run):
        run.return_value.returncode = 0
        run.return_value.stdout = run.return_value.stderr = ""
        old = self.root / "resume.pdf"
        old.write_bytes(b"previous")
        with self.assertRaises(ValueError):
            export_pdf(self.root / "resume.docx")
        self.assertEqual(old.read_bytes(), b"previous")
