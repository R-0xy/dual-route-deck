"""Verify generated PPTX decks (slide count, 16:9 aspect ratio, speaker notes, custom show XML)."""
from __future__ import annotations

import json
import sys
from pathlib import Path
from zipfile import ZipFile

from lxml import etree as ET
from pptx import Presentation

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from deck_data import SHORT_ROUTE, SLIDES  # noqa: E402

DIST = ROOT / "dist"


def verify_pptx(path: Path, expected_count: int, expect_custom_show: bool):
    assert path.exists(), f"Missing {path}"
    with ZipFile(path, "r") as zf:
        assert zf.testzip() is None, f"Corrupt ZIP structure in {path}"
        pres = ET.fromstring(zf.read("ppt/presentation.xml"))

    prs = Presentation(path)
    assert len(prs.slides) == expected_count, f"Expected {expected_count} slides, got {len(prs.slides)}"
    ratio = prs.slide_width / prs.slide_height
    assert abs(ratio - 16 / 9) < 0.01, f"Expected 16:9 aspect ratio, got {ratio:.4f}"

    notes_count = 0
    for slide in prs.slides:
        note_text = slide.notes_slide.notes_text_frame.text.strip()
        assert "中文讲义：" in note_text and "英文口述：" in note_text, "Missing bilingual speaker notes"
        notes_count += 1
    assert notes_count == expected_count

    if expect_custom_show:
        ns_p = "http://schemas.openxmlformats.org/presentationml/2006/main"
        ns_r = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
        all_ids = [s.get(f"{{{ns_r}}}id") for s in pres.findall(f"{{{ns_p}}}sldIdLst/{{{ns_p}}}sldId")]
        cust = pres.find(f"{{{ns_p}}}custShowLst/{{{ns_p}}}custShow")
        assert cust is not None, "Missing native PowerPoint Custom Show (<p:custShow>)"
        route = [all_ids.index(s.get(f"{{{ns_r}}}id")) + 1 for s in cust.findall(f"{{{ns_p}}}sldLst/{{{ns_p}}}sld")]
        assert route == SHORT_ROUTE, f"Custom show mismatch: {route} != {SHORT_ROUTE}"


def main():
    verify_pptx(DIST / "demo-deck-full.pptx", len(SLIDES), expect_custom_show=True)
    verify_pptx(DIST / "demo-deck-short.pptx", len(SHORT_ROUTE), expect_custom_show=False)
    print(json.dumps({"status": "ok", "fullSlides": len(SLIDES), "shortSlides": len(SHORT_ROUTE), "customShow": SHORT_ROUTE}))


if __name__ == "__main__":
    main()
