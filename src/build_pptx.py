"""Build native editable 16:9 PPTX decks (full deck with PowerPoint Custom Show + short route deck)."""
from __future__ import annotations

import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from lxml import etree as ET
from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

from deck_data import CARDS, CHART_DATA, META, READINGS, SHORT_ROUTE, SLIDES, chapter_for

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"

INK = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x47, 0x55, 0x69)
ACCENT = RGBColor(0x1E, 0x3A, 0x8A)
TEAL = RGBColor(0x0D, 0x94, 0x88)
AMBER = RGBColor(0xD9, 0x77, 0x06)
SURFACE = RGBColor(0xF8, 0xFA, 0xFC)
LINE = RGBColor(0xCB, 0xD5, 0xE1)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TINT = RGBColor(0xFE, 0xF3, 0xC7)


def set_text(tf, text: str, size: float, color: RGBColor = INK, bold: bool = False, align=PP_ALIGN.LEFT):
    tf.clear()
    tf.word_wrap = True
    for idx, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        run = p.add_run()
        run.text = line
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
        run.font.name = "Arial"


def add_rect(slide, x, y, w, h, fill=SURFACE, border=None):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    shape.adjustments[0] = 0.04
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    if border:
        shape.line.color.rgb = border
        shape.line.width = Pt(1.2)
    else:
        shape.line.fill.background()
    return shape


def add_header_footer(slide, page_num: int, total: int, slide_data: dict, orig_page: int):
    chap_no, chap_name = chapter_for(orig_page)
    tb = slide.shapes.add_textbox(Inches(0.75), Inches(0.45), Inches(9.6), Inches(0.65))
    set_text(tb.text_frame, slide_data["title"], 28, ACCENT, bold=True)

    sub = slide.shapes.add_textbox(Inches(0.75), Inches(1.08), Inches(9.8), Inches(0.42))
    set_text(sub.text_frame, slide_data["cn"], 14, MUTED)

    chap = slide.shapes.add_textbox(Inches(10.6), Inches(0.48), Inches(2.0), Inches(0.55))
    set_text(chap.text_frame, f"{chap_no:02d} · {chap_name}", 12, MUTED, align=PP_ALIGN.RIGHT)

    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(6.88), Inches(11.83), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = LINE
    line.line.fill.background()

    foot = slide.shapes.add_textbox(Inches(0.75), Inches(6.95), Inches(9.5), Inches(0.32))
    set_text(foot.text_frame, slide_data["source"], 10.5, MUTED)

    pno = slide.shapes.add_textbox(Inches(11.1), Inches(6.95), Inches(1.48), Inches(0.32))
    set_text(pno.text_frame, f"{page_num:02d} / {total:02d}", 10.5, MUTED, align=PP_ALIGN.RIGHT)


def populate_slide(slide, orig_page: int, slide_data: dict, display_num: int, display_total: int):
    if orig_page == 1:
        bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5))
        bg.fill.solid()
        bg.fill.fore_color.rgb = WHITE
        bg.line.fill.background()

        panel = add_rect(slide, 7.6, 0.7, 5.0, 6.1, fill=SURFACE, border=LINE)
        set_text(
            panel.text_frame,
            "SINGLE SOURCE\n\nsrc/deck_data.py\n  ↓\n• Offline HTML Deck\n• Native Editable PPTX\n• Bilingual Speaker Notes\n• Automated Regression Checks",
            15,
            INK,
        )

        eyebrow = slide.shapes.add_textbox(Inches(0.8), Inches(1.0), Inches(6.4), Inches(0.4))
        set_text(eyebrow.text_frame, "OPEN-SOURCE PRESENTATION TEMPLATE", 12, ACCENT, bold=True)

        title = slide.shapes.add_textbox(Inches(0.8), Inches(1.5), Inches(6.4), Inches(1.8))
        set_text(title.text_frame, "Dual-Route\nAcademic Deck", 42, INK, bold=True)

        sub = slide.shapes.add_textbox(Inches(0.8), Inches(3.55), Inches(6.4), Inches(1.2))
        set_text(sub.text_frame, slide_data["cn"], 18, MUTED)

        presenter = slide.shapes.add_textbox(Inches(0.8), Inches(5.3), Inches(6.4), Inches(0.5))
        set_text(presenter.text_frame, META["presenter"], 14, ACCENT, bold=True)
        return

    add_header_footer(slide, display_num, display_total, slide_data, orig_page)

    if orig_page in READINGS:
        spec = READINGS[orig_page]
        quote_text = " ".join("".join(w for w, _ in line) for line in spec["lines"])
        box = add_rect(slide, 0.75, 1.75, 11.83, 2.15, fill=SURFACE, border=LINE)
        set_text(box.text_frame, f'"{quote_text}"', 22, INK, bold=True, align=PP_ALIGN.CENTER)

        for i, (label, exp) in enumerate(zip(spec["labels"], spec["explanations"])):
            col = i % 2
            row = i // 2
            card = add_rect(slide, 0.75 + col * 6.02, 4.15 + row * 1.28, 5.81, 1.12, fill=TINT if i == 0 else SURFACE, border=AMBER if i == 0 else LINE)
            set_text(card.text_frame, f"{label}：{exp}", 12.5, INK)
    elif orig_page in CARDS:
        cards = CARDS[orig_page]
        width = 3.72
        for i, (term, cn, phrase, ex) in enumerate(cards):
            x = 0.75 + i * (width + 0.33)
            card = add_rect(slide, x, 1.75, width, 4.75, fill=SURFACE, border=LINE)
            set_text(card.text_frame, f'{term}\n{cn}\n\n搭配：{phrase}\n\n例句：{ex.replace("*", "")}', 13.5, INK)
    elif orig_page == 7:
        # Native editable PowerPoint bar chart + summary card
        chart_data = CategoryChartData()
        chart_data.categories = [d["name"] for d in CHART_DATA]
        chart_data.add_series("达标样本", [d["wins"] for d in CHART_DATA])
        chart_data.add_series("总样本", [d["total"] for d in CHART_DATA])
        chart = slide.shapes.add_chart(
            XL_CHART_TYPE.BAR_CLUSTERED, Inches(0.75), Inches(1.75), Inches(7.7), Inches(4.8), chart_data
        ).chart
        chart.has_legend = True

        summary = add_rect(slide, 8.75, 1.75, 3.83, 4.8, fill=SURFACE, border=TEAL)
        set_text(
            summary.text_frame,
            "23 / 30\n(76.7%)\n\n跨三组基线均实现稳定领先。\n\n本页图表为原生 PowerPoint 图表，可直接在 Office / WPS 中双击编辑数据。",
            15,
            INK,
        )
    else:
        bullets = slide_data.get("pptx_bullets", [slide_data["cn"]])
        card = add_rect(slide, 0.75, 1.78, 11.83, 4.7, fill=SURFACE, border=LINE)
        text = "\n\n".join(f"•  {b}" for b in bullets)
        set_text(card.text_frame, text, 18, INK)


def attach_notes(slide, orig_page: int, slide_data: dict, is_full_deck: bool):
    prefix = "[可选扩展页]\n" if (is_full_deck and orig_page not in SHORT_ROUTE) else ""
    body = f'{prefix}中文讲义：{slide_data["note"]}\n\n英文口述：{slide_data["en"]}\n\n来源：{slide_data["source"]}'
    slide.notes_slide.notes_text_frame.text = body


def inject_custom_show(pptx_path: Path, show_name: str, route_pages: list[int]):
    """Add a native PowerPoint Custom Slide Show (<p:custShowLst>) to ppt/presentation.xml."""
    ns_p = "http://schemas.openxmlformats.org/presentationml/2006/main"
    ns_r = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
    with ZipFile(pptx_path, "r") as zin:
        parts = {name: zin.read(name) for name in zin.namelist()}

    pres = ET.fromstring(parts["ppt/presentation.xml"])
    sld_ids = pres.findall(f"{{{ns_p}}}sldIdLst/{{{ns_p}}}sldId")
    old_list = pres.find(f"{{{ns_p}}}custShowLst")
    if old_list is not None:
        pres.remove(old_list)

    cust_lst = ET.Element(f"{{{ns_p}}}custShowLst")
    cust_show = ET.SubElement(cust_lst, f"{{{ns_p}}}custShow", name=show_name, id="0")
    show_slides = ET.SubElement(cust_show, f"{{{ns_p}}}sldLst")
    for page in route_pages:
        rid = sld_ids[page - 1].get(f"{{{ns_r}}}id")
        ET.SubElement(show_slides, f"{{{ns_p}}}sld", {f"{{{ns_r}}}id": rid})

    # Insert custShowLst in valid OOXML order (after sldSz/notesSz, before defaultTextStyle/extLst)
    inserted = False
    for idx, child in enumerate(list(pres)):
        local = ET.QName(child).localname
        if local in ("defaultTextStyle", "extLst"):
            pres.insert(idx, cust_lst)
            inserted = True
            break
    if not inserted:
        pres.append(cust_lst)

    parts["ppt/presentation.xml"] = ET.tostring(pres, encoding="UTF-8", xml_declaration=True, standalone=True)
    with ZipFile(pptx_path, "w", compression=ZIP_DEFLATED) as zout:
        for name, data in parts.items():
            zout.writestr(name, data)


def build_deck(pages: list[int], output_path: Path, is_full_deck: bool):
    prs = Presentation()
    prs.core_properties.author = "R-0xy"
    prs.core_properties.last_modified_by = "R-0xy"
    prs.core_properties.title = META["title"]
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    for display_num, orig_page in enumerate(pages, start=1):
        slide = prs.slides.add_slide(blank)
        data = SLIDES[orig_page - 1]
        populate_slide(slide, orig_page, data, display_num, len(pages))
        attach_notes(slide, orig_page, data, is_full_deck=is_full_deck)
    prs.save(output_path)
    if is_full_deck:
        inject_custom_show(output_path, f"精简路线（{len(SHORT_ROUTE)}页）", SHORT_ROUTE)


def main():
    DIST.mkdir(parents=True, exist_ok=True)
    full_path = DIST / "demo-deck-full.pptx"
    short_path = DIST / "demo-deck-short.pptx"
    build_deck(list(range(1, len(SLIDES) + 1)), full_path, is_full_deck=True)
    build_deck(SHORT_ROUTE, short_path, is_full_deck=False)
    print(
        json.dumps(
            {
                "full": str(full_path),
                "full_bytes": full_path.stat().st_size,
                "short": str(short_path),
                "short_bytes": short_path.stat().st_size,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
