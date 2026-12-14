"""A4 layout with editable paragraphs, list items, links and tab stops."""

import re
import sys

from docx import Document
from docx.enum.style import WD_STYLE_TYPE
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.image.image import Image
from docx.opc.constants import RELATIONSHIP_TYPE
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

from .config import ICONS

INK = "111111"
NAVY = "1E3A8A"
FONT = {"win32": "Microsoft YaHei", "darwin": "PingFang SC"}.get(
    sys.platform, "Noto Sans CJK SC"
)


def _tag(name, **attrs):
    node = OxmlElement("w:" + name)
    for key, value in attrs.items():
        node.set(qn("w:" + key), str(value))
    return node


def _bullet_style(doc):
    """Define a compact hanging list independent of the Word UI language."""
    numbering = doc.part.numbering_part.element
    abstract = _tag("abstractNum", abstractNumId=60)
    abstract.append(_tag("multiLevelType", val="singleLevel"))
    level = _tag("lvl", ilvl=0)
    abstract.append(level)
    for key, val in [
        ("start", 1),
        ("numFmt", "bullet"),
        ("lvlText", "•"),
        ("lvlJc", "left"),
    ]:
        level.append(_tag(key, val=val))
    props = _tag("pPr")
    tabs = _tag("tabs")
    tabs.append(_tag("tab", val="num", pos=215))
    props.append(tabs)
    props.append(_tag("ind", left=215, hanging=185))
    level.append(props)
    run = _tag("rPr")
    run.append(_tag("rFonts", ascii="Arial", hAnsi="Arial", eastAsia="Arial"))
    run.append(_tag("sz", val=18))
    level.append(run)
    numbering.insert(0, abstract)
    instance = _tag("num", numId=60)
    instance.append(_tag("abstractNumId", val=60))
    numbering.append(instance)


class Layout:
    def __init__(self, theme):
        self.doc = Document()
        self.font = theme.get("font", FONT)
        self.latin = theme.get("latin", "Times New Roman")
        self.accent = theme.get("accent", "1D4ED8")
        self.size = theme.get("size", 9.5)
        self.line = theme.get("line", 13)
        self.gap = theme.get("gap", 2)
        sec = self.doc.sections[0]
        sec.page_width, sec.page_height = Mm(210), Mm(297)
        sec.left_margin = sec.right_margin = Pt(theme.get("margin", 30))
        sec.top_margin, sec.bottom_margin = Pt(27), Pt(18)
        sec.header_distance = sec.footer_distance = Pt(7)
        self.width = sec.page_width - sec.left_margin - sec.right_margin
        normal = self.doc.styles["Normal"]
        self.format(normal, self.size, False, INK)
        for name in (
            "Resume Name",
            "Contact Details",
            "Resume Section",
            "Work Experience",
            "Project Heading",
        ):
            style = self.doc.styles.add_style(name, WD_STYLE_TYPE.PARAGRAPH)
            style.base_style = normal
            if name == "Resume Section":
                style.element.get_or_add_pPr().append(_tag("outlineLvl", val=0))
        _bullet_style(self.doc)

    def format(self, run, size, bold, color):
        run.font.name = self.latin
        run.font.bold = bold
        run.font.size = Pt(size)
        run.font.color.rgb = RGBColor.from_string(color)
        run._element.get_or_add_rPr().rFonts.set(qn("w:eastAsia"), self.font)

    def write(
        self, p, text, bold=False, size=None, color=INK, url=None, underline=False
    ):
        run = p.add_run(text)
        self.format(run, size or self.size, bold, color)
        if underline:
            run.underline = True
        if url:
            link = OxmlElement("w:hyperlink")
            target = p.part.relate_to(
                url, RELATIONSHIP_TYPE.HYPERLINK, is_external=True
            )
            link.set(qn("r:id"), target)
            link.append(run._r)
            p._p.append(link)

    def paragraph(self, line, after=0, before=0, style="Normal", right=None):
        p = self.doc.add_paragraph(style=style)
        f = p.paragraph_format
        f.line_spacing = Pt(line)
        f.space_before, f.space_after = Pt(before), Pt(after)
        f.keep_together = True
        f.keep_with_next = style in (
            "Resume Section",
            "Resume Name",
            "Work Experience",
            "Project Heading",
        )
        if right is not None:
            f.tab_stops.add_tab_stop(self.width - Pt(right), WD_TAB_ALIGNMENT.RIGHT)
        for setting in ("autoSpaceDE", "autoSpaceDN", "snapToGrid"):
            p._p.get_or_add_pPr().append(_tag(setting, val=0))
        return p

    def icon(self, p, path, box, offset=0):
        # Fit the mark into a title-height square without stretching it.
        img = Image.from_file(str(path))
        scale = box / max(img.px_width, img.px_height)
        width, height = img.px_width * scale, img.px_height * scale
        run = p.add_run()
        run._r.get_or_add_rPr().append(_tag("position", val=offset))
        picture = run.add_picture(str(path), width=Pt(width), height=Pt(height))
        for side in "LRTB":
            picture._inline.set("dist" + side, "0")

    def header(self, profile):
        name = profile["name"]
        props = self.doc.core_properties
        props.author, props.title, props.comments = name, name + " · Resume", ""
        self.write(self.paragraph(22, 1, style="Resume Name"), name, True, 17)
        if "phone" in profile or "email" in profile:
            p = self.paragraph(13.5, style="Contact Details")
            if "phone" in profile:
                number = profile["phone"]
                self.icon(p, ICONS / "phone.png", 9.5, -2)
                self.write(
                    p, "  " + number, size=10, url="tel:" + number.replace(" ", "")
                )
            if "email" in profile:
                if "phone" in profile:
                    self.write(p, "   |   ", size=10)
                self.icon(p, ICONS / "mail.png", 10, -2)
                self.write(
                    p,
                    "  " + profile["email"],
                    size=10,
                    url="mailto:" + profile["email"],
                )
        if "github" in profile:
            url = profile["github"]
            p = self.paragraph(13.5, style="Contact Details")
            self.icon(p, ICONS / "git.png", 10, -2)
            self.write(p, "  " + url.split("://", 1)[-1], True, 10, url=url)
        if "education" in profile:
            p = self.paragraph(14, style="Contact Details", right=0)
            self.icon(p, ICONS / "edu.png", 11, -3)
            self.write(p, "  " + profile["education"], size=9.5)
            if "dates" in profile:
                self.write(p, "\t" + profile["dates"], True, 10)

    def section(self, title):
        p = self.paragraph(18, 4.5, 5, "Resume Section")
        border = _tag("pBdr")
        border.append(_tag("bottom", val="single", sz=8, color=self.accent, space=1))
        p._p.get_or_add_pPr().append(border)
        self.write(p, title, True, 13, self.accent)

    def job(self, item):
        p = self.paragraph(19, 2.2, style="Work Experience", right=6)
        p._p.get_or_add_pPr().append(_tag("shd", fill="F3F4F6", val="clear"))
        self.write(p, "  ")
        if "logo" in item:
            self.icon(p, item["logo"], 12, -4)
            self.write(p, "  ")
        self.write(p, item["name"], True, 10)
        if "role" in item:
            self.write(p, "   |   " + item["role"], True, 10)
        if "dates" in item:
            self.write(p, "\t" + item["dates"], True, 10)

    def project(self, item, first):
        p = self.paragraph(18, 3, 0 if first else 5, "Project Heading", right=0)
        p._p.get_or_add_pPr().append(_tag("textAlignment", val="center"))
        if "logo" in item:
            p.paragraph_format.tab_stops.add_tab_stop(Pt(14.5), WD_TAB_ALIGNMENT.LEFT)
            self.icon(p, item["logo"], 11.5)
            self.write(p, "\t")
        self.write(
            p, item["name"], True, 11.5, self.accent, item.get("url"), "url" in item
        )
        for key in ("module", "role"):
            if key in item:
                self.write(p, "   |   " + item[key], True, 10.5, NAVY)
        if "stars" in item:
            self.write(p, "\t")
            self.icon(p, ICONS / "star.png", 10)
            self.write(p, " " + item["stars"] + " stars", True, 10, self.accent)

    def body(self, content, bullet=False):
        p = self.paragraph(self.line, self.gap)
        if bullet:
            number = p._p.get_or_add_pPr().get_or_add_numPr()
            number.get_or_add_ilvl().val = 0
            number.get_or_add_numId().val = 60
        label = re.match(r"^[^：。*\n]{1,22}：", content)
        if label:
            self.write(p, label.group(), True, color=INK if bullet else NAVY)
            content = content[label.end() :]
        for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", content)):
            if part:
                self.write(p, part, bold=i % 2 == 1)


def render(data):
    """Return a python-docx Document ready for further editing or saving."""
    layout = Layout(data.get("theme", {}))
    layout.header(data["profile"])
    for section in data["sections"]:
        layout.section(section["title"])
        for i, item in enumerate(section["items"]):
            if item.get("type") == "job":
                layout.job(item)
            elif item.get("type") == "project":
                layout.project(item, first=i == 0)
            if "summary" in item:
                layout.body(item["summary"])
            for bullet in item.get("bullets", []):
                layout.body(bullet, bullet=True)
            if "note" in item:
                layout.body(item["note"])
    return layout.doc
