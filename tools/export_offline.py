"""Bundle the website and its local assets into a single HTML file."""

import base64
import html
import mimetypes
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "getthechainsmokersonbuild617.com" / "dist"
OUTPUT = ROOT / "output" / "Boston-at-617.html"


def data_url(path):
    mime = mimetypes.guess_type(str(path))[0] or "application/octet-stream"
    encoded = base64.b64encode(path.read_bytes()).decode("ascii")
    return f"data:{mime};base64,{encoded}"


def export():
    page = (SITE / "index.html").read_text(encoding="utf-8")
    css = (SITE / "style.css").read_text(encoding="utf-8")
    js = (SITE / "invite.js").read_text(encoding="utf-8")
    page = re.sub(r'  <(link rel="preload"|meta property="og:image").*?\n', "", page)
    page = page.replace('<link rel="stylesheet" href="style.css">', f"<style>{css}</style>")
    page = page.replace('  <script defer src="invite.js"></script>', "")

    # Reuse the full audio data URL for both download links.
    page = page.replace('href="Let-Boston-Open-for-You.mp3"', 'href="#invite" data-local-track')
    js = js.replace("const originalTrack = song.src;", """const originalTrack = song.src;
document.querySelectorAll('[data-local-track]').forEach(a => {
  a.href = originalTrack;
  a.download = 'Let Boston Open for You.mp3';
});""")
    for asset in sorted(SITE.rglob("*")):
        name = asset.relative_to(SITE).as_posix()
        if asset.suffix in {".ttf", ".jpg", ".jpeg", ".mp3", ".png", ".svg"} and name in page:
            page = page.replace(name, data_url(asset))

    page = page.replace("</body>", f"<script>{js}</script>\n</body>")
    licenses = "\n".join(
        path.name + "\n" + path.read_text(encoding="utf-8")
        for path in sorted((SITE / "fonts").glob("*LICENSE.txt"))
    )
    page = page.replace("</body>", f'<template id="font-licenses">{html.escape(licenses)}</template>\n</body>')
    if page.count("data:audio/mpeg;base64,") != 1 or 'src="invite.js"' in page:
        raise ValueError("Check the embedded song and script before exporting")
    OUTPUT.parent.mkdir(exist_ok=True)
    OUTPUT.write_text(page, encoding="utf-8")
    print(OUTPUT)


if __name__ == "__main__":
    export()
