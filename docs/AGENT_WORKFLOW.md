# AI-Assisted Presentation Workflow: Single Source + Visual Regression

This document summarizes a practical engineering workflow for using coding agents to author and refine academic presentations without drifting out of sync across HTML, PowerPoint, and speaker scripts.

## 1. Core Rule: Never Hand-Edit Generated Deliverables

All outputs (`dist/*.html`, `dist/*.pptx`, `dist/speaker-notes.md`, `dist/classroom-pack.zip`) must be treated as **build artifacts**, never primary source files.

- Edit structured content in `src/deck_data.py`.
- Rebuild every deliverable in one deterministic pipeline (`build_html.py` -> `build_pptx.py` -> `pack_offline.py`).
- Verify byte integrity via SHA-256 manifests when packaging offline classroom ZIPs.

## 2. Dual-Route Design Without Forking

Academic talks frequently require two durations (e.g., a complete archival/defense deck and a strict 10-minute classroom talk). Instead of copying and diverging two decks:

1. Maintain one ordered slide list (`SLIDES`).
2. Declare a subset list (`SHORT_ROUTE`).
3. Let the HTML runtime filter navigation, TOC, progress bar, and transition cues dynamically.
4. Let the PPTX builder emit both a native PowerPoint Custom Slide Show (`<p:custShowLst>`) inside the full deck and a standalone renumbered short deck.

## 3. Why Automated Script Checks Are Not Enough

A green exit code from XML or DOM tests catches broken links, missing speaker notes, and uncaught JS exceptions—but it can still miss visual defects such as:

- SVG marker misalignment or stroke clipping on fractional pixels;
- Text wrapping onto a footer line under a different OS font fallback;
- Static PowerPoint fallback figures drifting away from interactive HTML states.

**Recommended visual gate before publishing:**

1. Run `node tests/verify_html.cjs` in **offline** headless Chromium (`offline: true`, asserting zero `http/https` requests and zero console errors).
2. Convert generated `.pptx` files to PDF with LibreOffice (`soffice --headless --convert-to pdf`) and render pages to PNG thumbnails for a quick visual scan of every slide.
3. Confirm all third-party assets have clear open licenses and strip personal/local paths before pushing to a public repository.
