"""Validate the translation and localized sprite payload before distribution.

Run from the repository root: python -X utf8 scripts/check_release.py
This is a read-only check. Its output describes static asset coverage, not an
automatic proof that every screen in the game fits or is translated.
"""

import collections
import json
import re
from pathlib import Path

from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "translations" / "ru.json"
TEXTURES = ROOT / "assets" / "textures"
PLACEHOLDER = re.compile(r"\{\d+\}")
TAG = re.compile(r"</?[A-Za-z][^<>]*>")


def fail(message):
    raise SystemExit("FAIL: " + message)


def check_translation():
    entries = json.loads(CATALOG.read_text(encoding="utf-8"))["entries"]
    sources = set()
    for entry in entries:
        source, target = entry.get("source"), entry.get("target")
        if not isinstance(source, str) or not source or not isinstance(target, str) or not target.strip():
            fail("empty/malformed translation row")
        if source in sources:
            fail("duplicate source: " + repr(source))
        sources.add(source)
        if entry.get("mode") == "template":
            if collections.Counter(PLACEHOLDER.findall(source)) != collections.Counter(PLACEHOLDER.findall(target)):
                fail("template placeholder mismatch: " + repr(source))
        if TAG.findall(source) != TAG.findall(target):
            fail("TextMeshPro tag mismatch: " + repr(source))
    mandatory = ("START", "SETTINGS", "QUIT", "INSECTS & PATTERNS", "R/R-Click", "E/R-Click")
    for key in mandatory:
        if key not in sources:
            fail("missing critical translated label: " + key)
    print(f"TRANSLATIONS OK: {len(entries)} unique rows; {sum(e.get('mode') == 'template' for e in entries)} templates")


def check_textures():
    manifest = json.loads((TEXTURES / "manifest.json").read_text(encoding="utf-8"))
    image_entries = []
    for item in manifest:
        key = item["key"]
        localized = TEXTURES / "ru" / (key + ".png")
        if not localized.is_file():
            continue
        original = TEXTURES / "originals" / (key + ".png")
        if not original.is_file():
            fail("missing audit source image: " + key)
        with Image.open(localized) as new, Image.open(original) as old:
            dimensions = (item["width"], item["height"])
            if new.size != dimensions or old.size != dimensions:
                fail("sprite size mismatch: " + key)
            if new.convert("RGBA").tobytes() == old.convert("RGBA").tobytes():
                fail("localized sprite identical to source: " + key)
        image_entries.append(item)
    names = [e["name"] for e in image_entries]
    if len(names) != len(set(names)):
        fail("localized sprites have duplicate names, runtime ambiguity possible")
    for name in ("pp_postcard_title_noise", "music", "ambiance", "SFX"):
        if name not in names:
            fail("missing essential localized sprite " + name)
    print(f"TEXTURES OK: {len(image_entries)}/{len(manifest)} selected sprites; all dimensions and names valid")
    if not any(e["name"] == "halp_1" for e in image_entries):
        print("WARNING: the large tutorial background halp_1 still contains English lettering")


if __name__ == "__main__":
    check_translation()
    check_textures()
