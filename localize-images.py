#!/usr/bin/env python3
"""
Download every remote (Pexels) image used by the site into ./Images and point
Index.html / Style.css at the local copies, so the site has no external image
dependencies.

Usage (run once, from this folder, with an internet connection):

    python3 localize-images.py            # download + rewrite
    python3 localize-images.py --dry-run  # just list what would happen

Originals are kept as Index.html.bak / Style.css.bak. Pexels photos are free to
use without attribution (https://www.pexels.com/license/).
"""
import re
import sys
import shutil
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMAGES = ROOT / "Images"
TARGETS = [ROOT / "Index.html", ROOT / "Style.css"]
URL_RE = re.compile(r"https://images\.pexels\.com/photos/(\d+)/[^\s'\")]+")
EXT_BY_TYPE = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}


def download(url: str, dest_no_ext: Path) -> Path:
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (site image localizer)"})
    with urllib.request.urlopen(req, timeout=60) as resp:
        ext = EXT_BY_TYPE.get(resp.headers.get_content_type(), ".jpg")
        dest = dest_no_ext.with_suffix(ext)
        with open(dest, "wb") as fh:
            shutil.copyfileobj(resp, fh)
    return dest


def main(dry_run: bool = False) -> int:
    texts = {p: p.read_text(encoding="utf-8") for p in TARGETS if p.exists()}
    urls = {}  # url -> photo id, in first-seen order
    for text in texts.values():
        for m in URL_RE.finditer(text):
            urls.setdefault(m.group(0), m.group(1))

    if not urls:
        print("No remote Pexels images found - nothing to do.")
        return 0

    print(f"Found {len(urls)} remote image(s).")
    IMAGES.mkdir(exist_ok=True)
    replacements = {}
    used = set()
    for url, pid in urls.items():
        stem = f"pexels-{pid}"
        n = 2
        while stem in used:  # same photo requested with different sizes
            stem = f"pexels-{pid}-{n}"
            n += 1
        used.add(stem)
        if dry_run:
            print(f"  would download {url}\n        -> Images/{stem}.<ext>")
            replacements[url] = f"Images/{stem}.jpg"
            continue
        try:
            saved = download(url, IMAGES / stem)
        except Exception as exc:  # keep going; leave that URL untouched
            print(f"  FAILED {url}\n         {exc}")
            continue
        print(f"  saved  Images/{saved.name}")
        replacements[url] = f"Images/{saved.name}"

    if dry_run:
        return 0

    for path, text in texts.items():
        new = text
        # longest URLs first so a short URL never clobbers part of a longer one
        for url in sorted(replacements, key=len, reverse=True):
            new = new.replace(url, replacements[url])
        if new != text:
            shutil.copy(path, path.with_name(path.name + ".bak"))
            path.write_text(new, encoding="utf-8")
            print(f"Updated {path.name} (backup: {path.name}.bak)")

    failed = len(urls) - len(replacements)
    print("Done." if not failed else f"Done with {failed} failure(s) - re-run to retry those.")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main("--dry-run" in sys.argv))
