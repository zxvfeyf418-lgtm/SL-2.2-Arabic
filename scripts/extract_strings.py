#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Extract user-visible strings from an apktool decoded APK for human localization."""
import re, sys
import xml.etree.ElementTree as ET
from collections import defaultdict
from pathlib import Path

SKIP = re.compile(r'^(?:https?://|wss?://|ftp://|data:|file:|@[+*]?(?:string|drawable|mipmap|color|style|id|layout|xml)/|\\?attr/|#[0-9a-fA-F]{3,8}$|\\d+(?:\\.\\d+)?$|[A-Z0-9_./:+-]{2,}$)')
TOKEN = re.compile(r'^(?:%[0-9$sdfox]+|\\\\[ntr]|[a-zA-Z0-9_.-]+\\.(?:png|jpg|webp|ttf|otf|json))$')
TEXT_ATTRS = {"text","hint","contentDescription","label","title","summary","textOn","textOff","dialogTitle","prompt"}

def usable(value):
    value = " ".join((value or "").split())
    if len(value) < 2 or any("\u0600" <= c <= "\u06ff" for c in value):
        return False
    if SKIP.match(value) or TOKEN.match(value) or value.startswith("<?xml"):
        return False
    if value.startswith("@") or value.startswith("?"):
        return False
    return True

def main(root):
    found = defaultdict(set)
    res = root / "res"
    for path in res.rglob("*.xml"):
        try:
            tree = ET.parse(path)
        except Exception:
            continue
        for elem in tree.getroot().iter():
            if elem.tag in ("string", "item") and elem.get("translatable", "true") != "false":
                value = elem.text or ""
                if usable(value):
                    found[" ".join(value.split())].add(f"{path.relative_to(root)} :: {elem.get('name', elem.tag)}")
            elif elem.tag == "plurals":
                for item in elem.findall("item"):
                    value = item.text or ""
                    if usable(value):
                        found[" ".join(value.split())].add(f"{path.relative_to(root)} :: {elem.get('name','plurals')}[{item.get('{http://schemas.android.com/apk/res/android}quantity','item')}]")
            for attr, value in elem.attrib.items():
                local = attr.split("}")[-1].split(":")[-1]
                if local in TEXT_ATTRS and usable(value):
                    found[" ".join(value.split())].add(f"{path.relative_to(root)} :: @{local}")
    for smali in root.glob("smali*/**/*.smali"):
        try:
            text = smali.read_text(encoding="utf-8", errors="replace")
        except Exception:
            continue
        for match in re.finditer(r'const-string(?:/jumbo)?\\s+[^,]+,\\s*"((?:[^"\\\\]|\\\\.)*)"', text):
            value = match.group(1).replace(r"\\n", " ").replace(r"\\t", " ")
            if usable(value):
                found[" ".join(value.split())].add(f"{smali.relative_to(root)} :: const-string")
    lines = ["SL 2.2 — النصوص التي تحتاج ترجمة يدوية", "=" * 55,
             f"Unique strings: {len(found)}", "",
             "Each entry includes the source file and resource key/context.", ""]
    for i, (value, locations) in enumerate(sorted(found.items(), key=lambda x: x[0].casefold()), 1):
        lines.append(f"{i}. {value}")
        for loc in sorted(locations)[:8]:
            lines.append(f"   - {loc}")
        if len(locations) > 8:
            lines.append(f"   - ... and {len(locations)-8} more locations")
    out = root.parent / "manual_translation_queue.txt"
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Extracted {len(found)} unique candidate strings to {out}")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: extract_strings.py <decoded_apk_dir>")
    main(Path(sys.argv[1]))
