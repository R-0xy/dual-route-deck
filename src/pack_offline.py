"""Bundle verified HTML, PPTX, and Windows-friendly speaker notes into an offline ZIP."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
ZIP_DATE = (2026, 1, 1, 0, 0, 0)


def win_utf8(text: str) -> bytes:
    return text.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8-sig")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def main():
    html = (DIST / "demo-deck.html").read_bytes()
    full_pptx = (DIST / "demo-deck-full.pptx").read_bytes()
    short_pptx = (DIST / "demo-deck-short.pptx").read_bytes()
    notes_md = (DIST / "speaker-notes.md").read_text(encoding="utf-8")
    licenses = (ROOT / "THIRD_PARTY_LICENSES.md").read_text(encoding="utf-8")

    readme_txt = (
        "Dual-Route Academic Deck — Offline Classroom Pack\n\n"
        "1. Extract this ZIP archive completely before presenting.\n"
        "2. Open 01-demo-deck.html in Edge or Chrome (press F for fullscreen, N for notes).\n"
        "   Use the bottom '⋯' menu to switch between Full Route and Short Route.\n"
        "3. Or open 02-demo-deck-full.pptx / 03-demo-deck-short.pptx in PowerPoint or WPS.\n"
        "4. 04-speaker-notes.txt can be read directly in Windows Notepad (UTF-8 with BOM).\n"
    )

    entries = {
        "classroom-pack/00-START-HERE.txt": win_utf8(readme_txt),
        "classroom-pack/01-demo-deck.html": html,
        "classroom-pack/02-demo-deck-full.pptx": full_pptx,
        "classroom-pack/03-demo-deck-short.pptx": short_pptx,
        "classroom-pack/04-speaker-notes.txt": win_utf8(notes_md),
        "classroom-pack/05-THIRD-PARTY-LICENSES.txt": win_utf8(licenses),
    }

    manifest = {name: {"bytes": len(data), "sha256": sha256_bytes(data)} for name, data in entries.items()}
    entries["classroom-pack/manifest.json"] = win_utf8(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")

    out_zip = DIST / "classroom-pack.zip"
    with ZipFile(out_zip, "w") as bundle:
        for name, data in entries.items():
            info = ZipInfo(name, ZIP_DATE)
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            bundle.writestr(info, data)

    with ZipFile(out_zip, "r") as check:
        assert check.testzip() is None, "ZIP integrity check failed"
        for name, data in entries.items():
            assert check.read(name) == data, f"Mismatch in {name}"

    print(json.dumps({"zip": str(out_zip), "bytes": out_zip.stat().st_size, "sha256": sha256_bytes(out_zip.read_bytes())}))


if __name__ == "__main__":
    main()
