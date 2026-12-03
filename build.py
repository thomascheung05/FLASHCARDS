#!/usr/bin/env python3
"""Build the flashcard viewer.

All flashcard sets live in Flashcards_Sets/, with one folder per class.
A class folder holds one or more .md flashcard files and the images they
use, either loose or grouped in subfolders (images sit beside the .md
file that references them):

    Flashcards_Sets/
        HENVPaus/
            HENVPaus FlashCards.md
            p02_001.png
        Another Class/
            Lecture 1/
                cards.md
                diagram.png

To add a set, drop it into its class folder (or a new class folder) and
rebuild. Every class becomes a tab on the page at ./_site/index.html, and
each class's images are copied to _site/<class>/ keeping their subfolders.

Usage:  python3 build.py
"""

import json
import re
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SETS = ROOT / "Flashcards_Sets"
OUT = ROOT / "_site"
IMAGE_RE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}


def visible(path, base):
    """True unless some part of path below base is hidden or starts with "_"."""
    return not any(p.startswith((".", "_")) for p in path.relative_to(base).parts)


def find_classes():
    """Class folders in Flashcards_Sets/ that contain at least one .md file
    (at any depth). Hidden folders and folders starting with "_" are skipped."""
    if not SETS.is_dir():
        raise SystemExit(f"Folder not found: {SETS}")
    classes = []
    for folder in sorted(SETS.iterdir(), key=lambda p: p.name.lower()):
        if not folder.is_dir() or not visible(folder, SETS):
            continue
        if any(visible(md, SETS) for md in folder.rglob("*.md")):
            classes.append(folder)
    return classes


def main():
    classes = find_classes()
    if not classes:
        raise SystemExit(f"No class folders with .md flashcard files found in {SETS}.")

    sources = []
    for folder in classes:
        mds = [md for md in folder.rglob("*.md") if visible(md, SETS)]
        for md in sorted(mds, key=lambda p: p.relative_to(folder).as_posix().lower()):
            rel_dir = md.parent.relative_to(folder).as_posix()
            sources.append({
                "course": folder.name,
                "dir": "" if rel_dir == "." else rel_dir,
                "file": md.name,
                "text": md.read_text(encoding="utf-8"),
            })

    # Warn about images referenced in the markdown but missing beside it.
    for src in sources:
        for ref in sorted(set(IMAGE_RE.findall(src["text"]))):
            if re.match(r"^(https?:|data:|/)", ref, re.I):
                continue
            if not (SETS / src["course"] / src["dir"] / ref).exists():
                where = "/".join(p for p in (src["course"], src["dir"]) if p)
                print(f"WARNING: image not found in {where}/: {ref}")

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    for folder in classes:
        for img in folder.rglob("*"):
            if img.is_file() and img.suffix.lower() in IMAGE_EXTS and visible(img, SETS):
                dest = OUT / folder.name / img.relative_to(folder)
                dest.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(img, dest)

    template = (ROOT / "viewer" / "template.html").read_text(encoding="utf-8")
    # Escape "</" so the card text can never close the <script> tag early.
    payload = json.dumps(sources, ensure_ascii=False).replace("</", "<\\/")
    html = template.replace("/*__SOURCES__*/[]", payload)
    (OUT / "index.html").write_text(html, encoding="utf-8")

    names = ", ".join(f.name for f in classes)
    print(f"Embedded {len(sources)} flashcard set(s) from {len(classes)} class(es) ({names}) into {OUT / 'index.html'}")


if __name__ == "__main__":
    main()
