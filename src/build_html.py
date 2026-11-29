"""Build the single-file offline HTML presentation, Markdown speaker outline, and notes JSON."""
from __future__ import annotations

import json
import re
from html import escape
from pathlib import Path

from deck_data import (
    CARDS,
    CHART_DATA,
    FLOW_STEPS,
    META,
    READINGS,
    SHORT_BRIDGES,
    SHORT_ROUTE,
    SLIDES,
    chapter_for,
)

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
DIST = ROOT / "dist"


def safe_inline_script(text: str) -> str:
    return text.replace("</script", "<\\/script")


def build_html() -> Path:
    DIST.mkdir(parents=True, exist_ok=True)
    sections = []
    for idx, slide in enumerate(SLIDES, start=1):
        chap_no, chap_name = chapter_for(idx)
        classes = " ".join(
            part
            for part in ["slide", slide.get("kind", ""), "active visible" if idx == 1 else ""]
            if part
        )
        page_no = f'<span class="page-no">{idx:02d} / {len(SLIDES):02d}</span>' if idx > 1 else ""
        sections.append(
            f'<section class="{classes}" id="slide-{idx}" aria-label="第 {idx} 页：{escape(slide["title"])}" '
            f'aria-hidden="{"false" if idx == 1 else "true"}" {"" if idx == 1 else "inert"} data-chapter="{chap_no}">\n'
            f'  <header class="slide-header">'
            f'<div><h2 data-edit>{escape(slide["title"])}</h2><p data-edit>{escape(slide["cn"])}</p></div>'
            f'<span class="chapter"><b>{chap_no:02d}</b>{escape(chap_name)}</span></header>\n'
            f'  <div class="content">{slide["body"]}</div>\n'
            f'  <footer class="slide-footer"><span>{escape(slide["source"])}</span>{page_no}</footer>\n'
            f"</section>"
        )

    toc_buttons = "".join(
        f'<button type="button" data-toc="{i}">{i + 1:02d} · {escape(s["title"])}</button>'
        for i, s in enumerate(SLIDES)
    )

    notes_payload = [
        {"title": s["title"], "cn": s["cn"], "note": s["note"], "en": s["en"]}
        for s in SLIDES
    ]
    deck_config = {
        "title": META["title"],
        "shortRoute": SHORT_ROUTE,
        "fullLabel": META["full_label"],
        "shortLabel": META["short_label"],
        "storageKey": META["storage_key"],
        "exportFilename": META["export_filename"],
        "notes": notes_payload,
        "shortBridges": {str(k): list(v) for k, v in SHORT_BRIDGES.items()},
        "readingExplanations": {str(k): v["explanations"] for k, v in READINGS.items()},
        "flowSteps": {str(k): v for k, v in FLOW_STEPS.items()},
        "chartData": CHART_DATA,
    }

    css = (ASSETS / "viewport.css").read_text(encoding="utf-8") + "\n" + (ASSETS / "theme.css").read_text(encoding="utf-8")
    anime_js = safe_inline_script((ASSETS / "vendor/anime.umd.min.js").read_text(encoding="utf-8"))
    d3_js = safe_inline_script((ASSETS / "vendor/d3-7.9.0.min.js").read_text(encoding="utf-8"))
    motion_js = safe_inline_script((ASSETS / "motion.js").read_text(encoding="utf-8"))
    runtime_js = safe_inline_script((ASSETS / "runtime.js").read_text(encoding="utf-8"))
    licenses = (ROOT / "THIRD_PARTY_LICENSES.md").read_text(encoding="utf-8")

    html = f"""<!DOCTYPE html>
<html lang="zh-CN" data-motion>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{escape(META["title"])}</title>
<meta name="description" content="{escape(META["description"])}">
<style>
{css}
</style>
</head>
<body>
<a class="skip-link" href="#deckStage">跳至演示内容</a>
<div class="deck-viewport">
  <main class="deck-stage" id="deckStage" tabindex="-1">
{"".join(sections)}
  </main>
</div>
<nav class="deck-controls" aria-label="演示控制">
  <button type="button" id="prev" aria-label="上一步或上一页">←</button>
  <span id="counter" class="counter">01 / {len(SLIDES):02d}</span>
  <span id="stepStatus" class="stage-step"></span>
  <button type="button" id="next" aria-label="下一步或下一页">→</button>
  <button type="button" id="toc">目录</button>
  <button type="button" id="noteButton">讲稿</button>
  <div class="more-wrap">
    <button type="button" id="more" aria-expanded="false" aria-controls="moreMenu" aria-label="更多功能">⋯</button>
    <div class="more-menu" id="moreMenu">
      <label for="routeMode">演讲路线</label>
      <select id="routeMode" aria-label="选择演讲路线">
        <option value="full">{escape(META["full_label"])}</option>
        <option value="short">{escape(META["short_label"])}</option>
      </select>
      <button type="button" id="fullButton">全屏 · F</button>
      <button type="button" id="motionButton">关闭动效</button>
      <button type="button" id="editButton">编辑文字</button>
      <button type="button" id="exportButton">导出 HTML</button>
      <button type="button" id="printButton">打印 / PDF</button>
    </div>
  </div>
</nav>
<div class="progress" id="progress"></div>
<div class="edit-status">文字编辑中 · 本地自动保存 · Esc 退出</div>
<div class="toast" id="toast" role="status"></div>
<dialog class="dialog" id="notesDialog" aria-labelledby="noteTitle">
  <button type="button" class="dialog-close" data-close="notesDialog">关闭</button>
  <h2 id="noteTitle"></h2>
  <p id="noteCn"></p>
  <p class="note-en" id="noteEn" lang="en"></p>
  <p id="noteBridge"></p>
</dialog>
<dialog class="dialog" id="tocDialog" aria-labelledby="tocTitle">
  <button type="button" class="dialog-close" data-close="tocDialog">关闭</button>
  <h2 id="tocTitle">{escape(META["full_label"])}</h2>
  <div class="toc-grid">{toc_buttons}</div>
</dialog>
<script type="text/plain" id="third-party-licenses">{safe_inline_script(licenses)}</script>
<script>{anime_js}</script>
<script>{d3_js}</script>
<script>const DECK_CONFIG = {json.dumps(deck_config, ensure_ascii=False).replace("</", "<\\/")};</script>
<script>{motion_js}\n{runtime_js}</script>
</body>
</html>
"""
    out_html = DIST / "demo-deck.html"
    out_html.write_text(html, encoding="utf-8")

    # Synchronized Markdown speaker outline
    lines = [
        f'# {META["title"]} · 逐页讲稿',
        "",
        f'- 完整路线：共 {len(SLIDES)} 页',
        f'- 精简路线：第 {", ".join(map(str, SHORT_ROUTE))} 页（共 {len(SHORT_ROUTE)} 页）',
        "",
    ]
    for idx, slide in enumerate(SLIDES, start=1):
        body_note, _, bridge = slide["note"].partition("\n\n转场：")
        route_tag = "精简路线核心页" if idx in SHORT_ROUTE else "完整路线扩展页"
        lines.extend([
            f'## 第 {idx} 页 · {slide["title"]}（{route_tag}）',
            "",
            f'**页面要点：** {slide["cn"]}',
            "",
            f'**中文讲述：** {body_note}',
            "",
            f'**英文口述：** {slide["en"]}',
            "",
        ])
        if idx in CARDS:
            lines.extend(["| 英文术语 | 中文释义 | 常用搭配 | 例句 |", "| --- | --- | --- | --- |"])
            for term, cn, phrase, ex in CARDS[idx]:
                lines.append(f'| **{term}** | {cn} | {phrase} | {ex.replace("*", "**")} |')
            lines.append("")
        if bridge:
            lines.extend([f"**完整路线转场：** {bridge}", ""])
        if idx in SHORT_BRIDGES and any(SHORT_BRIDGES[idx]):
            lines.extend([f'**精简路线转场：** {" ".join(SHORT_BRIDGES[idx]).strip()}', ""])
    (DIST / "speaker-notes.md").write_text("\n".join(lines).rstrip() + "\n", encoding="utf-8")
    (DIST / "notes.json").write_text(json.dumps(notes_payload, ensure_ascii=False, indent=2), encoding="utf-8")

    print(json.dumps({"html": str(out_html), "slides": len(SLIDES), "bytes": out_html.stat().st_size}, ensure_ascii=False))
    return out_html


if __name__ == "__main__":
    build_html()
