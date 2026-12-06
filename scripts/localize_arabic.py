#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
localize_arabic.py — SL 2.2 Full Arabic Localization
Operates on APKTool-decoded directory structure.
Usage: python3 localize_arabic.py <decoded_apk_dir>
"""

import os
import re
import sys
import json
import shutil
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

# ─── Translation table ───────────────────────────────────────────────────────
# Format: "original_key_or_value": "arabic_translation"
# Keys matching strings.xml resource names → used by key
# Values used as fallback text match
TRANSLATIONS: Dict[str, str] = {
    # ── App-level / generic ──────────────────────────────────────────────────
    "app_name":             "SL 2.2",          # brand name — keep
    "ok":                   "موافق",
    "cancel":               "إلغاء",
    "yes":                  "نعم",
    "no":                   "لا",
    "close":                "إغلاق",
    "back":                 "رجوع",
    "next":                 "التالي",
    "save":                 "حفظ",
    "delete":               "حذف",
    "edit":                 "تعديل",
    "add":                  "إضافة",
    "remove":               "إزالة",
    "search":               "بحث",
    "settings":             "الإعدادات",
    "language":             "اللغة",
    "apply":                "تطبيق",
    "done":                 "تم",
    "loading":              "جاري التحميل…",
    "error":                "خطأ",
    "warning":              "تحذير",
    "info":                 "معلومات",
    "success":              "نجاح",
    "failed":               "فشل",
    "retry":                "إعادة المحاولة",
    "confirm":              "تأكيد",
    "continue":             "متابعة",
    "exit":                 "خروج",
    "share":                "مشاركة",
    "copy":                 "نسخ",
    "paste":                "لصق",
    "select":               "اختر",
    "select_all":           "تحديد الكل",
    "clear":                "مسح",
    "reset":                "إعادة ضبط",
    "update":               "تحديث",
    "refresh":              "تحديث",
    "help":                 "مساعدة",
    "about":                "حول التطبيق",
    "version":              "الإصدار",
    "profile":              "الملف الشخصي",
    "account":              "الحساب",
    "logout":               "تسجيل الخروج",
    "login":                "تسجيل الدخول",
    "register":             "إنشاء حساب",
    "username":             "اسم المستخدم",
    "password":             "كلمة المرور",
    "email":                "البريد الإلكتروني",
    "phone":                "رقم الهاتف",
    "name":                 "الاسم",
    "submit":               "إرسال",
    "send":                 "إرسال",
    "receive":              "استقبال",
    "connect":              "اتصال",
    "disconnect":           "قطع الاتصال",
    "connected":            "متصل",
    "disconnected":         "غير متصل",
    "status":               "الحالة",
    "online":               "متصل بالإنترنت",
    "offline":              "غير متصل بالإنترنت",
    "enable":               "تفعيل",
    "disable":              "تعطيل",
    "enabled":              "مفعّل",
    "disabled":             "معطّل",
    "notification":         "إشعار",
    "notifications":        "الإشعارات",
    "message":              "رسالة",
    "messages":             "الرسائل",
    "home":                 "الرئيسية",
    "menu":                 "القائمة",
    "more":                 "المزيد",
    "less":                 "أقل",
    "show":                 "عرض",
    "hide":                 "إخفاء",
    "details":              "التفاصيل",
    "list":                 "القائمة",
    "grid":                 "شبكة",
    "filter":               "تصفية",
    "sort":                 "ترتيب",
    "none":                 "لا شيء",
    "all":                  "الكل",
    "other":                "أخرى",
    "general":              "عام",
    "advanced":             "متقدم",
    "basic":                "أساسي",
    "custom":               "مخصص",
    "default":              "افتراضي",
    "auto":                 "تلقائي",
    "manual":               "يدوي",
    "unlimited":            "غير محدود",
    "limited":              "محدود",
    "free":                 "مجاني",
    "paid":                 "مدفوع",
    "premium":              "بريميوم",
    "pro":                  "برو",
    "trial":                "تجريبي",
    "expire":               "انتهاء الصلاحية",
    "expired":              "انتهت الصلاحية",
    "active":               "نشط",
    "inactive":             "غير نشط",

    # ── Network / VPN / Proxy specific ──────────────────────────────────────
    "server":               "الخادم",
    "servers":              "الخوادم",
    "server_list":          "قائمة الخوادم",
    "server_address":       "عنوان الخادم",
    "server_port":          "منفذ الخادم",
    "port":                 "المنفذ",
    "protocol":             "البروتوكول",
    "proxy":                "الوكيل",
    "proxy_settings":       "إعدادات الوكيل",
    "vpn":                  "VPN",
    "vpn_settings":         "إعدادات VPN",
    "connection":           "الاتصال",
    "connection_settings":  "إعدادات الاتصال",
    "connection_failed":    "فشل الاتصال",
    "connection_timeout":   "انتهت مهلة الاتصال",
    "connecting":           "جاري الاتصال…",
    "reconnecting":         "إعادة الاتصال…",
    "disconnecting":        "جاري قطع الاتصال…",
    "speed":                "السرعة",
    "ping":                 "البينغ",
    "latency":              "التأخير",
    "bandwidth":            "عرض النطاق",
    "traffic":              "حركة البيانات",
    "upload":               "رفع",
    "download":             "تنزيل",
    "data_usage":           "استهلاك البيانات",
    "ip_address":           "عنوان IP",
    "dns":                  "DNS",
    "dns_settings":         "إعدادات DNS",
    "encryption":           "التشفير",
    "auth":                 "المصادقة",
    "authentication":       "المصادقة",
    "key":                  "المفتاح",
    "certificate":          "الشهادة",
    "config":               "الإعداد",
    "configuration":        "الإعداد",
    "import":               "استيراد",
    "export":               "تصدير",
    "scan":                 "مسح",
    "qr_code":              "رمز QR",
    "url":                  "الرابط",
    "link":                 "الرابط",
    "token":                "الرمز",
    "api_key":              "مفتاح API",

    # ── Login / Auth screens ─────────────────────────────────────────────────
    "login_title":          "تسجيل الدخول",
    "login_button":         "دخول",
    "login_failed":         "فشل تسجيل الدخول",
    "login_success":        "تم تسجيل الدخول بنجاح",
    "invalid_credentials":  "بيانات الدخول غير صحيحة",
    "enter_username":       "أدخل اسم المستخدم",
    "enter_password":       "أدخل كلمة المرور",
    "forgot_password":      "نسيت كلمة المرور؟",
    "remember_me":          "تذكرني",
    "auto_login":           "تسجيل دخول تلقائي",
    "logout_confirm":       "هل تريد تسجيل الخروج؟",
    "session_expired":      "انتهت الجلسة، يرجى إعادة تسجيل الدخول",

    # ── Settings ─────────────────────────────────────────────────────────────
    "settings_title":       "الإعدادات",
    "general_settings":     "الإعدادات العامة",
    "network_settings":     "إعدادات الشبكة",
    "security_settings":    "إعدادات الأمان",
    "appearance":           "المظهر",
    "theme":                "السمة",
    "dark_mode":            "الوضع الداكن",
    "light_mode":           "الوضع الفاتح",
    "language_settings":    "إعدادات اللغة",
    "interface_language":   "لغة الواجهة",
    "arabic":               "العربية",

    # ── Errors ───────────────────────────────────────────────────────────────
    "error_unknown":        "خطأ غير معروف",
    "error_network":        "خطأ في الشبكة",
    "error_server":         "خطأ في الخادم",
    "error_timeout":        "انتهت المهلة",
    "error_permission":     "لا توجد صلاحية",
    "error_file":           "خطأ في الملف",
    "error_parse":          "خطأ في قراءة البيانات",
    "error_auth":           "خطأ في المصادقة",
    "error_not_found":      "غير موجود",
    "error_invalid":        "قيمة غير صالحة",
    "try_again":            "حاول مرة أخرى",
    "no_internet":          "لا يوجد اتصال بالإنترنت",
    "check_connection":     "تحقق من اتصالك بالإنترنت",

    # ── Dialogs / Popups ─────────────────────────────────────────────────────
    "dialog_title_error":   "خطأ",
    "dialog_title_info":    "معلومات",
    "dialog_title_confirm": "تأكيد",
    "dialog_title_warning": "تحذير",
    "dialog_ok":            "موافق",
    "dialog_cancel":        "إلغاء",
    "dialog_yes":           "نعم",
    "dialog_no":            "لا",
    "delete_confirm":       "هل أنت متأكد من الحذف؟",
    "exit_confirm":         "هل تريد الخروج من التطبيق؟",

    # ── Subscription / Keys ──────────────────────────────────────────────────
    "subscription":         "الاشتراك",
    "subscribe":            "اشترك",
    "plan":                 "الخطة",
    "activate":             "تفعيل",
    "activation_key":       "مفتاح التفعيل",
    "enter_key":            "أدخل مفتاح التفعيل",
    "key_valid":            "المفتاح صالح",
    "key_invalid":          "المفتاح غير صالح",
    "key_expired":          "انتهت صلاحية المفتاح",
    "days_remaining":       "الأيام المتبقية",
    "valid_until":          "صالح حتى",

    # ── Russian text common in SL-type apps ──────────────────────────────────
    "Настройки":            "الإعدادات",
    "Подключиться":         "اتصال",
    "Отключиться":          "قطع الاتصال",
    "Серверы":              "الخوادم",
    "Профиль":              "الملف الشخصي",
    "Выход":                "خروج",
    "Войти":                "دخول",
    "Пароль":               "كلمة المرور",
    "Имя пользователя":     "اسم المستخدم",
    "Ошибка":               "خطأ",
    "Успешно":              "نجاح",
    "Загрузка":             "جاري التحميل",
    "Подключение":          "جاري الاتصال",
    "Отмена":               "إلغاء",
    "Сохранить":            "حفظ",
    "Удалить":              "حذف",
    "Добавить":             "إضافة",
    "Поиск":                "بحث",
    "Главная":              "الرئيسية",
    "Меню":                 "القائمة",
    "Уведомления":          "الإشعارات",
    "О приложении":         "حول التطبيق",
    "Версия":               "الإصدار",
    "Язык":                 "اللغة",
    "Тема":                 "السمة",
    "Тёмная тема":          "الوضع الداكن",
    "Светлая тема":         "الوضع الفاتح",
    "Общие":                "عام",
    "Сеть":                 "الشبكة",
    "Безопасность":         "الأمان",
    "Протокол":             "البروتوكول",
    "Порт":                 "المنفذ",
    "Адрес":                "العنوان",
    "Статус":               "الحالة",
    "Скорость":             "السرعة",
    "Трафик":               "حركة البيانات",
    "Подписка":             "الاشتراك",
    "Активировать":         "تفعيل",
    "Ключ":                 "المفتاح",
    "Дней осталось":        "الأيام المتبقية",
    "Действителен до":      "صالح حتى",
    "Нет интернета":        "لا يوجد اتصال بالإنترنت",
    "Попробовать снова":    "حاول مرة أخرى",
    "Подтвердить":          "تأكيد",
    "Да":                   "نعم",
    "Нет":                  "لا",
    "ОК":                   "موافق",
    "Закрыть":              "إغلاق",
    "Назад":                "رجوع",
    "Далее":                "التالي",
    "Готово":               "تم",
}

# Keys/values to never translate (technical, brand, protocol names)
SKIP_PATTERNS = [
    r'^com\.',           # package names
    r'^android\.',       # android refs
    r'^\$\{',           # variable references
    r'^@',              # resource references
    r'^#',              # colors
    r'^\d+$',           # pure numbers
    r'^https?://',      # URLs
    r'^\+\d',           # phone with country code
    r'^[A-Z]{2,10}$',   # protocol abbreviations (TCP, UDP, AES, etc.)
]

SKIP_KEYS = {
    'package', 'versionCode', 'versionName', 'minSdkVersion',
    'targetSdkVersion', 'compileSdkVersion', 'platformBuildVersionCode',
    'platformBuildVersionName', 'android:versionCode', 'android:versionName',
}


def should_skip_value(value: str) -> bool:
    """Return True if this value should not be translated."""
    v = value.strip()
    if not v or len(v) < 2:
        return True
    for pat in SKIP_PATTERNS:
        if re.match(pat, v):
            return True
    # Already Arabic
    if any('\u0600' <= c <= '\u06FF' for c in v):
        return True
    return False


def translate_value(value: str) -> str:
    """
    Translate a string value. Preserves format specifiers, HTML tags,
    newlines. Returns original if no translation found.
    """
    if should_skip_value(value):
        return value

    # Try exact match first
    if value in TRANSLATIONS:
        return TRANSLATIONS[value]

    # Try stripped match
    stripped = value.strip()
    if stripped in TRANSLATIONS:
        return TRANSLATIONS[stripped]

    # Try case-insensitive match for single-word values
    lower = stripped.lower()
    for k, v in TRANSLATIONS.items():
        if k.lower() == lower:
            return v

    return value  # No translation found, return original


def process_strings_xml(filepath: Path, report: list) -> int:
    """Process a strings.xml file. Returns count of translated strings."""
    count = 0
    try:
        tree = ET.parse(filepath)
        root = tree.getroot()
        modified = False

        for elem in root.iter():
            if elem.tag in ('string', 'item'):
                key = elem.get('name', '')
                if key in SKIP_KEYS:
                    continue
                old_val = elem.text or ''
                if old_val.strip():
                    new_val = translate_value(old_val)
                    if new_val != old_val:
                        elem.text = new_val
                        count += 1
                        modified = True
                        report.append(('translated', key, old_val, new_val))
                    else:
                        report.append(('skipped', key, old_val, ''))

            elif elem.tag == 'plurals':
                key = elem.get('name', '')
                for item in elem.findall('item'):
                    old_val = item.text or ''
                    if old_val.strip():
                        new_val = translate_value(old_val)
                        if new_val != old_val:
                            item.text = new_val
                            count += 1
                            modified = True
                            report.append(('translated', f'{key}[{item.get("quantity","")}]', old_val, new_val))

            elif elem.tag == 'string-array':
                key = elem.get('name', '')
                for idx, item in enumerate(elem.findall('item')):
                    old_val = item.text or ''
                    if old_val.strip():
                        new_val = translate_value(old_val)
                        if new_val != old_val:
                            item.text = new_val
                            count += 1
                            modified = True
                            report.append(('translated', f'{key}[{idx}]', old_val, new_val))

        if modified:
            # Preserve XML declaration and encoding
            ET.indent(tree, space='    ')
            tree.write(filepath, encoding='utf-8', xml_declaration=True)

    except ET.ParseError as e:
        report.append(('error', str(filepath), str(e), ''))
        print(f'  ⚠ XML parse error in {filepath}: {e}')

    return count


def ensure_arabic_values_dir(res_dir: Path) -> Path:
    """Create values-ar directory if missing, copy from values/ if needed."""
    values_dir = res_dir / 'values'
    ar_dir = res_dir / 'values-ar'

    if not ar_dir.exists():
        ar_dir.mkdir(parents=True)

    # If no strings.xml in ar dir, copy from values/
    ar_strings = ar_dir / 'strings.xml'
    base_strings = values_dir / 'strings.xml'
    if not ar_strings.exists() and base_strings.exists():
        shutil.copy2(base_strings, ar_strings)
        print(f'  → Copied strings.xml to {ar_dir}')

    return ar_dir


def apply_rtl_to_manifest(manifest_path: Path) -> bool:
    """Add supportsRtl and locale config to AndroidManifest.xml."""
    if not manifest_path.exists():
        return False

    content = manifest_path.read_text(encoding='utf-8')
    modified = False

    # Add supportsRtl if missing
    if 'supportsRtl' not in content:
        content = content.replace(
            '<application',
            '<application\n        android:supportsRtl="true"',
            1
        )
        modified = True

    # Set default locale to Arabic if localeConfig or defaultLocale missing
    if 'defaultLocale' not in content and 'localeConfig' not in content:
        # We'll handle this via locale override in code, not manifest patching
        pass

    if modified:
        manifest_path.write_text(content, encoding='utf-8')
        print(f'  → Added supportsRtl to AndroidManifest.xml')

    return modified


def remove_non_arabic_locale_dirs(res_dir: Path, report: list) -> int:
    """
    Remove locale-specific values dirs that are not Arabic.
    Keeps: values/, values-ar/, values-night/, values-v*/  (non-locale)
    Removes: values-ru/, values-en/, values-de/, etc.
    """
    removed = 0
    # Locale codes to remove (not Arabic, not base)
    locale_pattern = re.compile(r'^values-([a-z]{2,3})(?:-r[A-Z]{2})?$')

    for d in res_dir.iterdir():
        if not d.is_dir():
            continue
        m = locale_pattern.match(d.name)
        if m:
            lang = m.group(1)
            if lang not in ('ar', 'b+ar'):
                # It's a foreign locale dir — remove it
                shutil.rmtree(d)
                removed += 1
                report.append(('removed_locale', d.name, '', ''))
                print(f'  → Removed locale dir: {d.name}')

    return removed


def process_smali_files(smali_dir: Path, report: list) -> int:
    """
    Scan Smali files for hardcoded user-visible strings.
    Replaces known Russian/English strings with Arabic.
    """
    if not smali_dir.exists():
        return 0

    count = 0
    # Pattern: const-string v0, "some text"
    str_pattern = re.compile(r'(const-string[/p]* \w+, ")([^"]+)(")')

    for smali_file in smali_dir.rglob('*.smali'):
        content = smali_file.read_text(encoding='utf-8', errors='replace')
        new_content = content
        file_modified = False

        def replace_match(m):
            nonlocal file_modified, count
            prefix, val, suffix = m.group(1), m.group(2), m.group(3)
            translated = translate_value(val)
            if translated != val:
                file_modified = True
                count += 1
                report.append(('smali_translated', str(smali_file.name), val, translated))
                return prefix + translated + suffix
            return m.group(0)

        new_content = str_pattern.sub(replace_match, content)

        if file_modified:
            smali_file.write_text(new_content, encoding='utf-8')

    return count


def build_report(report: list, output_path: Path):
    """Write a human-readable localization report."""
    translated = [r for r in report if r[0] == 'translated']
    skipped    = [r for r in report if r[0] == 'skipped']
    smali      = [r for r in report if r[0] == 'smali_translated']
    removed    = [r for r in report if r[0] == 'removed_locale']
    errors     = [r for r in report if r[0] == 'error']

    lines = [
        "═══════════════════════════════════════════════════════════",
        "         SL 2.2 Arabic Localization Report",
        "═══════════════════════════════════════════════════════════",
        f"Strings translated (XML):   {len(translated)}",
        f"Strings skipped (XML):      {len(skipped)}",
        f"Strings translated (Smali): {len(smali)}",
        f"Locale dirs removed:        {len(removed)}",
        f"Errors:                     {len(errors)}",
        "",
        "── Translated Strings ──────────────────────────────────────",
    ]
    for _, key, old, new in translated:
        lines.append(f"  [{key}]\n    {old!r:40s} → {new!r}")

    lines += ["", "── Smali Translations ──────────────────────────────────────"]
    for _, fname, old, new in smali:
        lines.append(f"  {fname}: {old!r} → {new!r}")

    lines += ["", "── Skipped (no translation found) ──────────────────────────"]
    for _, key, old, _ in skipped[:50]:  # limit output
        lines.append(f"  [{key}] {old!r}")
    if len(skipped) > 50:
        lines.append(f"  ... and {len(skipped)-50} more")

    if errors:
        lines += ["", "── Errors ──────────────────────────────────────────────────"]
        for _, path, msg, _ in errors:
            lines.append(f"  {path}: {msg}")

    output_path.write_text('\n'.join(lines), encoding='utf-8')
    print(f'\n📄 Report written to {output_path}')


def main():
    if len(sys.argv) < 2:
        print("Usage: python3 localize_arabic.py <decoded_apk_dir> [--no-smali] [--no-remove-locales]")
        sys.exit(1)

    decoded_dir = Path(sys.argv[1])
    if not decoded_dir.exists():
        print(f"ERROR: Directory not found: {decoded_dir}")
        sys.exit(1)

    no_smali          = '--no-smali' in sys.argv
    no_remove_locales = '--no-remove-locales' in sys.argv

    res_dir      = decoded_dir / 'res'
    smali_dirs   = list(decoded_dir.glob('smali*'))
    manifest     = decoded_dir / 'AndroidManifest.xml'
    report: list = []

    print(f'\n🔍 Processing: {decoded_dir}')
    print(f'   res dir: {res_dir}')
    print(f'   smali dirs: {[str(d) for d in smali_dirs]}')

    total_xml   = 0
    total_smali = 0

    # 1. Ensure values-ar/ exists
    if res_dir.exists():
        print('\n[1/5] Setting up values-ar/ directory…')
        ar_dir = ensure_arabic_values_dir(res_dir)

        # 2. Process values-ar/strings.xml (primary target)
        print('\n[2/5] Processing strings.xml files…')
        for strings_file in res_dir.rglob('strings.xml'):
            # Process base values/ AND values-ar/
            print(f'  Processing: {strings_file}')
            total_xml += process_strings_xml(strings_file, report)

        # Also process other XML resources that may contain text
        for xml_file in res_dir.rglob('*.xml'):
            if xml_file.name == 'strings.xml':
                continue
            # Look for hardcoded text in other XML files
            content = xml_file.read_text(encoding='utf-8', errors='replace')
            # We only flag; actual translation is in strings.xml resources
            # Hardcoded text in layouts is harder to safely patch

        # 3. Remove foreign locale dirs
        if not no_remove_locales:
            print('\n[3/5] Removing non-Arabic locale directories…')
            remove_non_arabic_locale_dirs(res_dir, report)
        else:
            print('\n[3/5] Skipping locale dir removal (--no-remove-locales)')

    # 4. Patch AndroidManifest.xml
    print('\n[4/5] Patching AndroidManifest.xml…')
    apply_rtl_to_manifest(manifest)

    # 5. Smali translation
    if not no_smali:
        print('\n[5/5] Processing Smali files…')
        for smali_dir in smali_dirs:
            total_smali += process_smali_files(smali_dir, report)
    else:
        print('\n[5/5] Skipping Smali processing (--no-smali)')

    # Report
    report_path = decoded_dir.parent / 'localization_report.txt'
    build_report(report, report_path)

    print(f'\n✅ Done. Translated {total_xml} XML strings + {total_smali} Smali strings.')
    print(f'   Report: {report_path}')


if __name__ == '__main__':
    main()
