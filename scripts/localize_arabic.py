#!/usr/bin/env python3
import concurrent.futures
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(sys.argv[1] if len(sys.argv) > 1 else "work/decoded")
RES = ROOT / "res"
ANDROID_NS = "http://schemas.android.com/apk/res/android"
ET.register_namespace("android", ANDROID_NS)

IRAQI = {
    "Back": "رجوع", "Close": "إغلاق", "Open": "فتح", "Cancel": "إلغاء",
    "Save": "حفظ", "Delete": "حذف", "Search": "بحث", "Scan": "فحص",
    "Start": "ابدأ", "Stop": "إيقاف", "Settings": "الإعدادات",
    "Allow": "سماح", "Retry": "إعادة المحاولة", "Done": "تم",
    "Bluetooth is off": "البلوتوث مطفّي", "No devices found": "ما لكينا أجهزة",
    "No messages yet": "ماكو رسائل لحد هسه", "No description": "ماكو وصف",
    "Nothing found": "ما لكينا شي", "Unknown": "غير معروف",
    "This device": "هذا الجهاز", "No network": "ماكو اتصال بالشبكة",
    "English": "العربية", "Russian": "العربية", "System": "العربية",
    "You are on air": "إنت متصل هسه", "Off air": "غير متصل",
    "No cameras yet": "ماكو كاميرات لحد هسه",
    "No remotes yet": "ماكو أجهزة تحكم محفوظة لحد هسه",
    "No bands found. Tap “Find”.": "ما لكينا أساور. اضغط «بحث».",
    "Check the connection and try again.": "تأكد من الاتصال وجرّب مرة ثانية.",
    "Connect to Wi-Fi and try again.": "اتصل بالـ Wi-Fi وجرّب مرة ثانية.",
}
PLACEHOLDER = re.compile(r"(%(?:\\d+\\$)?[-#+ 0,(]*\\d*(?:\\.\\d+)?[a-zA-Z]|\\\\n|\\\\t|<[^>]+>)")

def protect(s):
    saved = []
    def repl(m):
        token = f"ZXQPH{len(saved)}QXZ"
        saved.append((token, m.group(0)))
        return token
    return PLACEHOLDER.sub(repl, s), saved

def translate_one(text):
    if text in IRAQI:
        return IRAQI[text]
    if not text or not re.search(r"[A-Za-z]", text):
        return text
    if re.fullmatch(r"[A-Z0-9_./:+#% -]+", text):
        return text
    if re.match(r"^(?:https?://|rtsp://|[a-zA-Z0-9_.-]+@[a-zA-Z0-9_.-]+)", text):
        return text
    protected, saved = protect(text)
    url = "https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=ar&dt=t&q=" + urllib.parse.quote(protected, safe="")
    last = None
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=25) as response:
                data = json.loads(response.read().decode("utf-8"))
            result = "".join(part[0] for part in data[0] if part and part[0])
            for token, original in saved:
                result = result.replace(token, original)
            return result
        except Exception as exc:
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"Translation failed for {text[:80]!r}: {last}")

def main():
    english_file = RES / "values-en" / "strings.xml"
    if not english_file.exists():
        raise SystemExit(f"Missing {english_file}")
    tree = ET.parse(english_file)
    root = tree.getroot()
    source = {}
    for node in root.findall("string"):
        name = node.get("name")
        if not name:
            continue
        source[name] = node.text or ""

    unique = list(dict.fromkeys(v for v in source.values() if v))
    print(f"Translating {len(unique)} unique strings from {len(source)} resources...")
    cache = {}
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(translate_one, value): value for value in unique}
        done = 0
        for future in concurrent.futures.as_completed(futures):
            value = futures[future]
            cache[value] = future.result()
            done += 1
            if done % 50 == 0:
                print(f"Translated {done}/{len(unique)}")

    translated = {}
    for name, value in source.items():
        translated[name] = cache.get(value, value)
    translated["settings_language_en"] = "العربية"
    translated["settings_language_ru"] = "العربية"
    translated["settings_language_system"] = "العربية"

    # Add the app's Arabic strings to every locale resource directory so the UI
    # stays Arabic even if Android or the in-app selector requests another locale.
    value_dirs = [p for p in RES.iterdir() if p.is_dir() and (p.name == "values" or p.name.startswith("values-"))]
    if not any(p.name == "values-ar" for p in value_dirs):
        (RES / "values-ar").mkdir(parents=True, exist_ok=True)
        value_dirs.append(RES / "values-ar")

    for directory in value_dirs:
        path = directory / "strings.xml"
        if path.exists():
            doc = ET.parse(path)
            target = doc.getroot()
        else:
            target = ET.Element("resources")
            doc = ET.ElementTree(target)
        existing = {n.get("name"): n for n in target.findall("string") if n.get("name")}
        for name, value in translated.items():
            node = existing.get(name)
            if node is None:
                node = ET.SubElement(target, "string", {"name": name})
            node.text = value
        doc.write(path, encoding="utf-8", xml_declaration=True)

    # Declare Arabic as the only Android 13+ per-app language.
    xml_dir = RES / "xml"
    xml_dir.mkdir(parents=True, exist_ok=True)
    locale_file = xml_dir / "locales_config.xml"
    locale_file.write_text(
        '<?xml version="1.0" encoding="utf-8"?>\\n'
        '<locale-config xmlns:android="http://schemas.android.com/apk/res/android">\\n'
        '    <locale android:name="ar" />\\n'
        '</locale-config>\\n',
        encoding="utf-8"
    )
    manifest = ROOT / "AndroidManifest.xml"
    mtree = ET.parse(manifest)
    mroot = mtree.getroot()
    app = mroot.find("application")
    if app is None:
        raise SystemExit("AndroidManifest.xml has no application element")
    app.set(f"{{{ANDROID_NS}}}localeConfig", "@xml/locales_config")
    mtree.write(manifest, encoding="utf-8", xml_declaration=True)
    print(f"Arabic resources written to {len(value_dirs)} locale directories.")

if __name__ == "__main__":
    main()
