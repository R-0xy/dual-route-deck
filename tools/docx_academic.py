"""Clean OOXML helpers for Chinese + English academic Word (.docx) documents.

Solves two common python-docx pain points:
1. East Asian vs. Latin font splitting (w:eastAsia vs. w:ascii / w:hAnsi).
2. Strict OOXML element ordering inside w:pPr, w:tblPr, w:tcPr, and w:trPr so
   Microsoft Word and WPS open generated files without repair warnings.
"""
from __future__ import annotations

from pathlib import Path
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

NAVY = RGBColor(0x1F, 0x38, 0x64)
ACCENT = RGBColor(0x2E, 0x74, 0xB5)
BLACK = RGBColor(0x1A, 0x1A, 0x1A)
GRAY = RGBColor(0x5A, 0x5A, 0x5A)

DEFAULT_CN_BODY = "宋体"
DEFAULT_CN_HEAD = "微软雅黑"
DEFAULT_LATIN = "Times New Roman"

P_ORDER = [
    "w:pStyle", "w:keepNext", "w:keepLines", "w:pageBreakBefore", "w:framePr", "w:widowControl",
    "w:numPr", "w:suppressLineNumbers", "w:pBdr", "w:shd", "w:tabs", "w:suppressAutoHyphens",
    "w:kinsoku", "w:wordWrap", "w:overflowPunct", "w:topLinePunct", "w:autoSpaceDE", "w:autoSpaceDN",
    "w:bidi", "w:adjustRightInd", "w:snapToGrid", "w:spacing", "w:ind", "w:contextualSpacing",
    "w:mirrorIndents", "w:suppressOverlap", "w:jc", "w:textDirection", "w:textAlignment",
    "w:textboxTightWrap", "w:outlineLvl", "w:divId", "w:cnfStyle", "w:rPr", "w:sectPr", "w:pPrChange",
]
TBL_ORDER = [
    "w:tblStyle", "w:tblpPr", "w:tblOverlap", "w:bidiVisual", "w:tblStyleRowBandSize",
    "w:tblStyleColBandSize", "w:tblW", "w:jc", "w:tblCellSpacing", "w:tblInd", "w:tblBorders",
    "w:shd", "w:tblLayout", "w:tblCellMar", "w:tblLook", "w:tblCaption", "w:tblDescription",
]
TC_ORDER = [
    "w:cnfStyle", "w:tcW", "w:gridSpan", "w:hMerge", "w:vMerge", "w:tcBorders", "w:shd",
    "w:noWrap", "w:tcMar", "w:textDirection", "w:tcFitText", "w:vAlign", "w:hideMark",
]
TR_ORDER = [
    "w:cnfStyle", "w:divId", "w:gridBefore", "w:gridAfter", "w:wBefore", "w:wAfter",
    "w:cantSplit", "w:trHeight", "w:tblHeader", "w:tblCellSpacing", "w:jc", "w:hidden",
]


def insert_ordered(parent, el, order: list[str]) -> None:
    """Insert an OOXML element respecting the schema child order."""
    tag = el.tag
    idx = order.index(tag) if tag in order else len(order)
    succ = order[idx + 1 :]
    parent.insert_element_before(el, *succ)


def set_run_font(
    run,
    size: float = 10.5,
    *,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = BLACK,
    cn: str = DEFAULT_CN_BODY,
    latin: str = DEFAULT_LATIN,
) -> None:
    """Apply consistent CJK + Latin fonts on a Word run."""
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    run.font.name = latin
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), latin)
    rFonts.set(qn("w:hAnsi"), latin)
    rFonts.set(qn("w:eastAsia"), cn)


def shade_cell(cell, hex_color: str) -> None:
    """Apply background shading to a table cell in valid OOXML order."""
    tcPr = cell._tc.get_or_add_tcPr()
    old = tcPr.find(qn("w:shd"))
    if old is not None:
        tcPr.remove(old)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    insert_ordered(tcPr, shd, TC_ORDER)


def style_three_line_table(table) -> None:
    """Apply academic three-line table borders (top 1.5pt, header bottom 0.75pt, bottom 1.5pt)."""
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    tblPr = table._tbl.tblPr
    old = tblPr.find(qn("w:tblBorders"))
    if old is not None:
        tblPr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for edge, val, sz in [
        ("top", "single", "12"),
        ("bottom", "single", "12"),
        ("left", "none", "0"),
        ("right", "none", "0"),
        ("insideH", "none", "0"),
        ("insideV", "none", "0"),
    ]:
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), val)
        if val != "none":
            el.set(qn("w:sz"), sz)
            el.set(qn("w:color"), "1F3864")
        borders.append(el)
    insert_ordered(tblPr, borders, TBL_ORDER)

    if table.rows:
        trPr = table.rows[0]._tr.get_or_add_trPr()
        if trPr.find(qn("w:tblHeader")) is None:
            insert_ordered(trPr, OxmlElement("w:tblHeader"), TR_ORDER)
        for cell in table.rows[0].cells:
            shade_cell(cell, "EEF3F8")


def create_sample_report(output_path: Path) -> Path:
    """Generate a minimal sample Chinese + English academic report to demonstrate usage."""
    doc = Document()
    for section in doc.sections:
        section.top_margin = Cm(2.5)
        section.bottom_margin = Cm(2.5)
        section.left_margin = Cm(2.5)
        section.right_margin = Cm(2.5)

    title = doc.add_paragraph()
    title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    set_run_font(title.add_run("中文学术报告排版示例"), size=16, bold=True, color=NAVY, cn=DEFAULT_CN_HEAD)

    intro = doc.add_paragraph()
    set_run_font(intro.add_run("本示例展示了使用 python-docx 实现中英文字体分离与规范三线表排版的方法。"), size=10.5)

    table = doc.add_table(rows=3, cols=3)
    headers = ["指标 Metric", "基线 Baseline", "改进版 Improved"]
    rows = [["准确率 Accuracy", "82.4%", "91.6%"], ["推理延迟 Latency", "18.2 ms", "9.5 ms"]]
    for c, h in enumerate(headers):
        set_run_font(table.rows[0].cells[c].paragraphs[0].add_run(h), size=10, bold=True, color=NAVY, cn=DEFAULT_CN_HEAD)
    for r_idx, row in enumerate(rows, start=1):
        for c, val in enumerate(row):
            set_run_font(table.rows[r_idx].cells[c].paragraphs[0].add_run(val), size=10)
    style_three_line_table(table)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    doc.save(output_path)
    return output_path


if __name__ == "__main__":
    out = Path(__file__).resolve().parents[1] / "dist" / "sample-academic-report.docx"
    print(f"Generated {create_sample_report(out)}")
