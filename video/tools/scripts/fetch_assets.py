"""Download open-licensed typography and Wikimedia Commons editorial/archival imagery with license logging."""

from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

VIDEO_ROOT = Path(__file__).resolve().parents[2]
FONTS_DIR = VIDEO_ROOT / "assets" / "fonts"
IMAGES_DIR = VIDEO_ROOT / "assets" / "images"
LICENSES_MD = VIDEO_ROOT / "assets" / "LICENSES.md"

HEADERS = {"User-Agent": "RST-Video-Production/1.0 (https://github.com/RealRatnadwip/rank-role-uncertainty)"}

# Direct TTF font files from GitHub open font repositories (SIL OFL 1.1)
FONT_SOURCES = [
    (
        "IBMPlexSans-Regular.ttf",
        "https://github.com/IBM/plex/raw/master/packages/plex-sans/fonts/complete/ttf/IBMPlexSans-Regular.ttf",
        "SIL Open Font License 1.1",
        "IBM Plex Sans",
    ),
    (
        "IBMPlexSans-Bold.ttf",
        "https://github.com/IBM/plex/raw/master/packages/plex-sans/fonts/complete/ttf/IBMPlexSans-Bold.ttf",
        "SIL Open Font License 1.1",
        "IBM Plex Sans",
    ),
    (
        "IBMPlexMono-Regular.ttf",
        "https://github.com/IBM/plex/raw/master/packages/plex-mono/fonts/complete/ttf/IBMPlexMono-Regular.ttf",
        "SIL Open Font License 1.1",
        "IBM Plex Mono",
    ),
    (
        "IBMPlexMono-Medium.ttf",
        "https://github.com/IBM/plex/raw/master/packages/plex-mono/fonts/complete/ttf/IBMPlexMono-Medium.ttf",
        "SIL Open Font License 1.1",
        "IBM Plex Mono",
    ),
    (
        "SourceSerif4-Bold.ttf",
        "https://github.com/adobe-fonts/source-serif/raw/release/TTF/SourceSerif4-Bold.ttf",
        "SIL Open Font License 1.1",
        "Adobe Source Serif 4",
    ),
    (
        "SourceSerif4-Regular.ttf",
        "https://github.com/adobe-fonts/source-serif/raw/release/TTF/SourceSerif4-Regular.ttf",
        "SIL Open Font License 1.1",
        "Adobe Source Serif 4",
    ),
]

# Wikimedia Commons search queries with strict title-match verification
COMMONS_TARGETS = [
    ("schrodinger.jpg", "Erwin Schrödinger (1933).jpg", "Erwin Schrödinger (1930 Schrödinger inequality)", "schrödinger"),
    ("cafe_table_coffee.jpg", "Coffee in Montreal (Unsplash)", "Everyday cafe conversation context", ""),
    ("friends_cafe_group.jpg", "Friends enjoy drinks and snacks at a table", "Social overlap / everyday social life context", ""),
    ("card_catalog.jpg", "Card catalog at the Indiana State Library", "Classical 1D ordinal indexing metaphor", ""),
]


def fetch_url(url: str) -> bytes:
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=25) as resp:
        return resp.read()


def search_commons_image(query: str, required_substr: str = "") -> dict | None:
    params = urllib.parse.urlencode({
        "action": "query",
        "generator": "search",
        "gsrnamespace": "6",
        "gsrsearch": f"{query} filetype:bitmap",
        "gsrlimit": "8",
        "prop": "imageinfo",
        "iiprop": "url|extmetadata|size|mime",
        "iiurlwidth": "1280",
        "format": "json",
    })
    url = f"https://commons.wikimedia.org/w/api.php?{params}"
    data = json.loads(fetch_url(url).decode("utf-8"))
    pages = list((data.get("query") or {}).get("pages", {}).values())
    pages.sort(key=lambda p: p.get("index", 999))
    for page in pages:
        title = page.get("title", "")
        if required_substr and required_substr.lower() not in title.lower():
            continue
        infos = page.get("imageinfo") or []
        if not infos:
            continue
        info = infos[0]
        mime = info.get("mime", "")
        if mime not in ("image/jpeg", "image/png"):
            continue
        meta = info.get("extmetadata") or {}
        lic = (meta.get("LicenseShortName") or {}).get("value", "")
        if not any(tag in lic.upper() for tag in ("PUBLIC DOMAIN", "PD", "CC0", "CC-BY", "CC BY")):
            continue
        thumb = info.get("thumburl") or info.get("url")
        if not thumb:
            continue
        return {
            "title": page.get("title", ""),
            "download_url": thumb,
            "page_url": info.get("descriptionurl", ""),
            "license": lic,
            "artist": (meta.get("Artist") or {}).get("value", "Unknown").replace("\n", " "),
        }
    return None


def main() -> None:
    FONTS_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

    lines = [
        "# Asset Provenance and Licenses",
        "",
        "All typography, archival portraits, and editorial photography used in the RST videos are",
        "openly licensed (SIL OFL 1.1, Public Domain, CC0, or CC-BY). Audio stems and sound effects",
        "are procedurally synthesized locally in Python (`video/tools/scripts/generate_audio.py`).",
        "",
        "## 1. Typography",
        "",
        "| File | Family | License | Source URL |",
        "| :--- | :--- | :--- | :--- |",
    ]

    for fname, url, lic, fam in FONT_SOURCES:
        dest = FONTS_DIR / fname
        if not dest.exists():
            try:
                dest.write_bytes(fetch_url(url))
                print(f"[FONT OK] {fname}")
            except Exception as exc:
                print(f"[FONT WARN] {fname}: {exc}")
                continue
        lines.append(f"| `fonts/{fname}` | {fam} | {lic} | {url} |")

    lines.extend([
        "",
        "## 2. Archival Portraits & Editorial Photography",
        "",
        "| Local File | Usage | Wikimedia Title | License | Page URL |",
        "| :--- | :--- | :--- | :--- | :--- |",
    ])

    for fname, query, usage, req_sub in COMMONS_TARGETS:
        dest = IMAGES_DIR / fname
        try:
            hit = search_commons_image(query, req_sub)
            if hit is None:
                print(f"[IMG MISS] {fname} ({query})")
                continue
            dest.write_bytes(fetch_url(hit["download_url"]))
            print(f"[IMG OK] {fname} <- {hit['title']} ({hit['license']})")
            lines.append(
                f"| `images/{fname}` | {usage} | {hit['title']} | {hit['license']} | {hit['page_url']} |"
            )
        except Exception as exc:
            print(f"[IMG WARN] {fname}: {exc}")

    LICENSES_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Wrote {LICENSES_MD}")


if __name__ == "__main__":
    main()
