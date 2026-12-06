#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Arabic localization for an Apktool-decoded Android application.

Usage: python3 scripts/localize_arabic.py <decoded_apk_dir>
Uses a reviewed manual Arabic dictionary only. Unknown strings are reported for manual translation; technical tokens are preserved.
"""
import concurrent.futures, json, os, re, shutil, sys
import xml.etree.ElementTree as ET
from pathlib import Path

TRANSLATIONS = {
 "OK":"موافق","Cancel":"إلغاء","Yes":"نعم","No":"لا","Close":"إغلاق",
 "Back":"رجوع","Next":"التالي","Save":"حفظ","Delete":"حذف","Edit":"تعديل",
 "Add":"إضافة","Remove":"إزالة","Search":"بحث","Settings":"الإعدادات",
 "Language":"اللغة","Apply":"تطبيق","Done":"تم","Loading…":"جارٍ التحميل…",
 "Loading...":"جارٍ التحميل...","Error":"خطأ","Warning":"تحذير","Info":"معلومات",
 "Success":"نجاح","Failed":"فشل","Retry":"إعادة المحاولة","Confirm":"تأكيد",
 "Continue":"متابعة","Exit":"خروج","Share":"مشاركة","Copy":"نسخ","Paste":"لصق",
 "Select":"اختيار","Select all":"تحديد الكل","Clear":"مسح","Reset":"إعادة ضبط",
 "Update":"تحديث","Refresh":"تحديث","Help":"مساعدة","About":"حول التطبيق",
 "Version":"الإصدار","Profile":"الملف الشخصي","Account":"الحساب",
 "Log in":"تسجيل الدخول","Login":"تسجيل الدخول","Log out":"تسجيل الخروج",
 "Logout":"تسجيل الخروج","Register":"إنشاء حساب","Username":"اسم المستخدم",
 "Password":"كلمة المرور","Email":"البريد الإلكتروني","Phone":"رقم الهاتف",
 "Name":"الاسم","Submit":"إرسال","Send":"إرسال","Connect":"اتصال",
 "Disconnect":"قطع الاتصال","Connected":"متصل","Disconnected":"غير متصل",
 "Status":"الحالة","Online":"متصل","Offline":"غير متصل","Enable":"تفعيل",
 "Disable":"تعطيل","Enabled":"مفعّل","Disabled":"معطّل","Notifications":"الإشعارات",
 "Message":"رسالة","Messages":"الرسائل","Home":"الرئيسية","Menu":"القائمة",
 "More":"المزيد","Show":"عرض","Hide":"إخفاء","Details":"التفاصيل",
 "All":"الكل","Other":"أخرى","General":"عام","Advanced":"متقدم",
 "Basic":"أساسي","Custom":"مخصص","Default":"افتراضي","Automatic":"تلقائي",
 "Manual":"يدوي","Server":"الخادم","Servers":"الخوادم","Server list":"قائمة الخوادم",
 "Server address":"عنوان الخادم","Port":"المنفذ","Protocol":"البروتوكول",
 "Proxy":"الوكيل","VPN":"VPN","Connection":"الاتصال","Connecting":"جارٍ الاتصال",
 "Connection failed":"فشل الاتصال","Speed":"السرعة","Ping":"زمن الاستجابة",
 "Latency":"زمن التأخير","Upload":"رفع","Download":"تنزيل","IP address":"عنوان IP",
 "Import":"استيراد","Export":"تصدير","Scan":"مسح","QR code":"رمز QR",
 "Subscription":"الاشتراك","Activate":"تفعيل","Activation key":"مفتاح التفعيل",
 "Invalid":"غير صالح","Expired":"منتهي الصلاحية","Active":"نشط",
 "No internet connection":"لا يوجد اتصال بالإنترنت","Try again":"حاول مرة أخرى",
 "Настройки":"الإعدادات","Подключиться":"اتصال","Отключиться":"قطع الاتصال",
 "Серверы":"الخوادم","Профиль":"الملف الشخصي","Выход":"خروج","Войти":"دخول",
 "Пароль":"كلمة المرور","Имя пользователя":"اسم المستخدم","Ошибка":"خطأ",
 "Успешно":"نجاح","Загрузка":"جارٍ التحميل","Подключение":"جارٍ الاتصال",
 "Отмена":"إلغاء","Сохранить":"حفظ","Удалить":"حذف","Добавить":"إضافة",
 "Поиск":"بحث","Главная":"الرئيسية","Меню":"القائمة","Уведомления":"الإشعارات",
 "О приложении":"حول التطبيق","Версия":"الإصدار","Язык":"اللغة","Тема":"المظهر",
 "Сеть":"الشبكة","Безопасность":"الأمان","Протокол":"البروتوكول","Порт":"المنفذ",
 "Адрес":"العنوان","Статус":"الحالة","Скорость":"السرعة","Трафик":"حركة البيانات",
 "Подписка":"الاشتراك","Активировать":"تفعيل","Ключ":"المفتاح",
 "Нет интернета":"لا يوجد اتصال بالإنترنت","Попробовать снова":"حاول مرة أخرى",
 "Подтвердить":"تأكيد","Да":"نعم","Нет":"لا","ОК":"موافق","Закрыть":"إغلاق",
 "Назад":"رجوع","Далее":"التالي","Готово":"تم",
}
# Reviewed translations for the main application interface.
KEY_TRANSLATIONS = {
 "appmanager_all":"الكل",
 "appmanager_card_desc":"استخراج ملف APK",
 "appmanager_card_detail":"قائمة التطبيقات المثبّتة. اضغط على أي تطبيق حتى تحفظ ملف APK مالته بالتنزيلات.",
 "appmanager_count":"عدد التطبيقات: %1$d",
 "appmanager_downloads":"التنزيلات",
 "appmanager_empty":"ما لكينا أي نتيجة",
 "appmanager_extracted":"تم حفظ APK: %1$s",
 "appmanager_failed":"ما گدرنا نستخرج التطبيق: %1$s",
 "appmanager_mine":"تطبيقاتي",
 "appmanager_overline":"التطبيقات",
 "appmanager_saved":"تم حفظ APK",
 "appmanager_search":"بحث",
 "appmanager_share":"مشاركة APK",
 "appmanager_title":"مدير التطبيقات",
 "audit_back_cd":"رجوع",
 "audit_card_desc":"تسجيل دخول الراوتر",
 "audit_copied":"تم النسخ",
 "audit_count":"عدد التركيبات: %1$d",
 "audit_default_set_name":"مجموعة جديدة",
 "audit_empty_hint":"أضف عناصر أكثر أو استورد قائمتك الخاصة.",
 "audit_empty_title":"ماكو نتائج",
 "audit_entry_import":"استيراد قاعدة بيانات مخصّصة",
 "audit_entry_import_hint":"صيغة قاعدة البيانات: كل زوج بسطر",
 "audit_entry_imported":"تم الاستيراد: %1$s",
 "audit_entry_local_network":"السماح بالوصول إلى الشبكة المحلية",
 "audit_entry_open":"فتح",
 "audit_entry_pick_file":"اختيار ملف TXT",
 "audit_entry_remove":"إزالة",
 "audit_entry_settings_cd":"إعدادات متقدمة",
 "audit_error_hint":"تأكد من اتصال الشبكة وحاول مرة ثانية.",
 "audit_error_title":"ما كدرنا نكمل",
 "audit_found":"تم العثور على: %1$d",
 "audit_gateway_chip":"البوابة",
 "audit_method_basic":"أساسي",
 "audit_method_form":"نموذج",
 "audit_method_telnet":"تلنت",
 "audit_no_surface_hint":"هذا العنوان ما بيه تسجيل دخول ويب أو تلنت.",
 "audit_no_surface_title":"ما لكينا نقطة دخول",
 "audit_open_panel":"فتح اللوحة",
 "audit_opening":"جارٍ فتح اللوحة…",
 "audit_overline":"فحص الوصول",
 "audit_progress":"تم الفحص",
 "audit_progress_value":"%1$s / %2$s",
 "audit_retry":"إعادة المحاولة",
 "audit_scheme_http":"HTTP",
 "audit_scheme_https":"HTTPS",
 "audit_scheme_telnet":"Telnet",
 "audit_screen_title":"لوحة الإدارة",
 "audit_set_delete_cd":"حذف المجموعة",
 "audit_sets_close_cd":"إغلاق",
 "audit_sets_empty_title":"ماكو مجموعات لحد الآن",
 "audit_sets_import":"استيراد",
 "audit_sets_open":"مجموعاتي",
 "audit_sets_overline":"قواعد البيانات",
 "audit_sets_screen_title":"مجموعاتي",
 "audit_sources_title":"التركيبات",
 "audit_stop":"إيقاف",
 "audit_stopped":"تم إيقاف الفحص.",
 "audit_surface_label":"تم العثور على نقطة دخول",
 "audit_surface_port":"%1$s · المنفذ %2$d",
 "audit_target_label":"عنوان IP الهدف",
 "audit_title":"فحص لوحة الإدارة",
 "audit_web_fail_title":"تعذّر تحميل اللوحة",
 "audit_web_retry":"إعادة المحاولة",
 "ble_apple_enhanced":"مطوّر",
 "ble_apple_legacy":"قديم",
 "ble_back_cd":"رجوع",
 "ble_bt_enable":"تشغيل",
 "ble_bt_off":"البلوتوث مطفّي",
 "ble_card_desc":"نوافذ منبثقة",
 "ble_chat_bt_off":"البلوتوث مطفّي",
 "ble_chat_card_desc":"محادثة عبر البلوتوث",
 "ble_chat_desc_none":"بدون وصف",
 "ble_chat_empty":"ماكو رسائل لحد الآن",
 "ble_chat_empty_hint":"شغّل المحادثة واكتب رسالة. الأجهزة القريبة راح تشوفها.",
 "ble_chat_input_hint":"اكتب رسالة",
 "ble_chat_offline":"غير متصل",
 "ble_chat_online":"أنت متصل",
 "ble_chat_open_settings":"تفعيل",
 "ble_chat_peer_desc":"الوصف",
 "ble_chat_peer_hint":"إذا الجهاز القريب ما أرسل شي لمدة 30 ثانية راح ينشال من القائمة.",
 "ble_chat_peer_id":"المعرّف",
 "ble_chat_peer_overline":"جهاز قريب",
 "ble_chat_peer_seen":"آخر حزمة",
 "ble_chat_perm_button":"سماح",
 "ble_chat_perm_title":"مطلوب إذن",
 "ble_chat_send_cd":"إرسال",
 "ble_chat_settings":"إعدادات محادثة BLE",
 "ble_chat_title":"محادثة BLE",
 "ble_chip_crash":"تعطّل",
 "ble_chip_custom":"اسمي",
 "ble_clear":"إعادة ضبط",
 "ble_jam_bt_off":"البلوتوث مطفّي",
 "ble_jam_mode_classic":"منافذ كلاسيكية",
 "ble_jam_mode_gatt":"BLE GATT",
 "ble_jam_mode_section":"الوضع",
 "ble_jam_open_settings":"تفعيل",
 "ble_jam_packet_label":"الحزمة",
 "ble_jam_perm_button":"سماح",
 "ble_jam_perm_title":"مطلوب إذن",
 "ble_jam_rssi_dbm":"dBm",
 "ble_jam_scan":"بحث",
 "ble_jam_scan_stop":"إيقاف",
 "ble_jam_stat_conns":"اتصالات",
 "ble_jam_stat_packets":"حزم",
 "ble_jam_stat_pps":"حزمة/ثانية",
 "ble_jam_status_idle":"جاهز",
 "ble_jam_status_scanning":"جارٍ فحص الأجهزة القريبة",
 "ble_jam_status_starting":"جارٍ البدء",
 "ble_scan_bt_off":"البلوتوث مطفّي",
 "ble_scan_card_detail":"يجمع حزم البلوتوث اللي تبثّها الأجهزة القريبة. يعرض الاسم والعنوان وقوة الإشارة والخدمات حتى تعرف الأجهزة الموجودة حولك.",
 "ble_scan_clear":"مسح",
 "ble_scan_close_cd":"إغلاق",
 "ble_scan_description":"حزم البلوتوث",
 "ble_scan_details":"مستكشف الإشارات · التفاصيل",
 "ble_scan_empty":"ما تم التقاط أي شي",
 "ble_scan_empty_hint":"اضغط ▶ حتى يبدأ الفحص وتظهر الأجهزة القريبة.",
 "ble_scan_idle":"متوقف",
 "ble_scan_label_mac":"عنوان MAC",
 "ble_scan_label_rssi":"قوة الإشارة",
 "ble_scan_label_tx":"قوة الإرسال",
 "ble_scan_label_uuids":"معرّف الخدمة UUID",
 "ble_scan_open_settings":"تفعيل",
 "ble_scan_overline":"الفحص",
 "ble_scan_packets_chip":"%d حزمة",
 "ble_scan_perm_button":"سماح",
 "ble_scan_perm_title":"الإذن مطلوب",
 "ble_scan_start_cd":"بدء الفحص",
 "ble_scan_stat_devices":"الأجهزة: %d",
 "ble_scan_stat_packets":"الحزم: %d",
 "ble_scan_stop_cd":"إيقاف الفحص",
 "ble_scan_title":"فاحص البلوتوث BLE",
 "ble_scan_tx_value":"%d dBm",
 "ble_scan_unknown":"جهاز غير معروف",
 "ble_search_empty":"ماكو نتائج مطابقة",
 "ble_search_hint":"بحث",
 "ble_section_android":"أندرويد",
 "ble_section_huawei":"هواوي",
 "ble_section_ios":"آيفون",
 "ble_section_samsung":"سامسونگ",
 "ble_section_vivo":"فيفو",
 "ble_section_windows":"ويندوز",
 "ble_sniff_empty":"ماكو نشاط بالإشارة حالياً",
 "ble_sniff_empty_hint":"اضغط ▶ حتى تظهر الحزم هنا.",
 "ble_sniff_no_data":"ماكو بيانات",
 "ble_tab_scanner":"الفاحص",
 "ble_tab_sniffer":"مستكشف الإشارات",
 "camera_back":"رجوع",
 "camera_card_desc":"الكاميرات الموجودة على شبكتك",
 "camera_card_detail":"يعثر على كاميرات ONVIF الموجودة على الشبكة المحلية ويتحقق من بث RTSP. إذا ما ظهرت الكاميرا فتأكد أنها متصلة بنفس الشبكة وأن ONVIF مفعّل. تگدر تفتح كاميرا أو تضيفها يدوياً باستخدام رابط RTSP أو عنوان ONVIF.",
 "camera_close":"إغلاق",
 "camera_connect":"اتصال",
 "camera_connecting":"جارٍ تحميل ملفات العرض…",
 "camera_credentials":"بيانات دخول الكاميرا",
 "camera_credentials_hint":"إذا الكاميرا تطلب اسم مستخدم وكلمة مرور فأدخلها هنا.",
 "camera_detail_hardware":"الطراز",
 "camera_detail_location":"الموقع",
 "camera_empty":"ماكو كاميرات لحد الآن",
 "camera_empty_hint":"تأكد من الشبكة أو أضف كاميرا يدوياً.",
 "camera_error_audit":"تعذّر فحص كلمة المرور.",
 "camera_error_auth":"الكاميرا تطلب تسجيل دخول أو رفضت بيانات الدخول.",
 "camera_error_detail":"التفاصيل: %1$s",
 "camera_error_discovery":"فشل البحث عن أجهزة ONVIF.",
 "camera_error_network":"ماكو اتصال بالشبكة المحلية.",
 "camera_error_onvif":"ما كدرنا نحمّل ملفات الكاميرا.",
 "camera_error_rtsp":"ما كدرنا نتحقق من بث RTSP.",
 "camera_error_url":"رابط RTSP غير صالح.",
 "camera_manual_add":"إضافة يدوية",
 "camera_manual_connect_cd":"فتح بث RTSP",
 "camera_manual_onvif_connect_cd":"الاتصال بكاميرا ONVIF",
 "camera_mode_onvif":"ONVIF",
 "camera_mode_rtsp":"RTSP",
 "camera_password":"كلمة المرور",
 "camera_password_empty":"بدون كلمة مرور",
 "camera_password_hide":"إخفاء كلمة المرور",
 "camera_password_hint":"كلمة المرور",
 "camera_password_show":"إظهار كلمة المرور",
 "camera_play":"مشاهدة",
 "camera_player_error":"خطأ بالتشغيل: %1$s",
 "camera_player_hint":"إذا ما اشتغل البث جرّب تبدّل RTP إلى TCP.",
 "camera_profile_selected":"محدد",
 "camera_profiles":"ملفات البث",
 "camera_ptz_checking":"جارٍ التحقق…",
 "camera_ptz_down":"تحريك للأسفل",
 "camera_ptz_error":"PTZ: %1$s",
 "camera_ptz_hint":"اضغط باستمرار حتى تتحرك الكاميرا وارفع إصبعك حتى تتوقف.",
 "camera_ptz_home":"الموضع الرئيسي",
 "camera_ptz_left":"تحريك لليسار",
 "camera_ptz_no_presets":"الكاميرا ما رجّعت أي مواضع محفوظة.",
 "camera_ptz_presets":"المواضع المحفوظة",
 "camera_ptz_right":"تحريك لليمين",
 "camera_ptz_title":"التحكم بالكاميرا PTZ",
 "camera_ptz_up":"تحريك للأعلى",
 "camera_ptz_zoom_in":"تقريب",
 "camera_ptz_zoom_out":"إبعاد",
 "camera_public_warning":"البث ظاهر بدون كلمة مرور",
 "camera_remove_stream":"إزالة",
 "camera_rtp_tcp":"RTP عبر TCP",
 "camera_rtp_udp":"RTP عبر UDP",
 "camera_saved_delete_cd":"حذف الاقتران",
 "camera_saved_title":"عمليات الاقتران المحفوظة",
 "camera_saved_use":"استخدام",
 "camera_scan":"البحث عن كاميرات",
 "camera_scan_cd":"البحث عن كاميرات ONVIF",
 "camera_scanning":"جارٍ البحث عن كاميرات",
 "camera_scanning_extended":"جارٍ فحص الشبكة الفرعية بالكامل…",
 "camera_scanning_quick":"جارٍ البحث عن أجهزة ONVIF…",
 "camera_search_deep":"فحص الشبكة بالكامل",
 "camera_search_deep_hint":"كل عناوين الشبكة /24 ومنافذ الكاميرات",
 "camera_search_found":"تم العثور على: %1$d",
 "camera_search_hint":"اختار طريقة البحث عن الكاميرات بالشبكة المحلية.",
 "camera_search_progress":"تم فحص %1$d من %2$d · تم العثور على %3$d",
 "camera_search_quick":"سريع",
 "camera_search_quick_hint":"بحث ONVIF عبر WS-Discovery",
 "camera_search_start":"بدء البحث",
 "camera_search_title":"البحث عن كاميرات",
 "camera_status_checking":"جارٍ التحقق…",
 "camera_status_offline":"ما تستجيب",
 "camera_status_online":"تستجيب",
 "camera_stop":"إيقاف البحث",
 "camera_stop_playback":"إيقاف",
 "camera_stream":"البث",
 "camera_title":"الكاميرات",
 "camera_username":"اسم المستخدم",
 "camera_username_hint":"اسم المستخدم",
 "chat_clear_history":"مسح سجل المحادثة",
 "chat_desc_hint":"لحد 54 حرف",
 "chat_desc_label":"وصف الملف الشخصي",
 "chat_desc_note":"يظهر للأجهزة القريبة",
 "chat_hide_nick":"إخفاء اسمي",
 "chat_nick_hint":"اسمك المستعار",
 "chat_nick_label":"الاسم المستعار",
 "chat_profile":"الملف الشخصي",
 "chat_save_history":"حفظ سجل المحادثة",
 "chat_show_desc":"إظهار الوصف للأجهزة القريبة",
 "device_details_audit":"لوحة الإدارة",
 "device_details_cameras":"الكاميرات",
 "device_details_cameras_hint":"إضافة %1$s إلى الكاميرات",
 "device_details_close_cd":"إغلاق",
 "device_details_copied":"تم النسخ",
 "device_details_copy_cd":"نسخ",
 "device_details_hostname":"اسم المضيف",
 "device_details_hostname_unknown":"ما تم التعرف عليه",
 "device_details_ip":"عنوان IP",
 "device_details_mac":"عنوان MAC",
 "device_details_mac_unavailable":"غير متوفر",
 "device_details_online":"متصل بالشبكة",
 "device_details_overline":"جهاز على الشبكة",
 "device_details_ports":"فحص المنافذ",
 "device_details_ports_hint":"TCP · 1–65535",
 "device_details_remote":"التحكم عن بُعد",
 "device_details_remote_hint":"ربط %1$s بجهاز التحكم",
 "device_details_type":"النوع",
 "device_details_wake":"تشغيل عبر الشبكة Wake-on-LAN",
 "device_details_wake_failed":"Wake-on-LAN: تعذّر إرسال الحزمة",
 "device_details_wake_hint":"حزمة سحرية · UDP :9",
 "device_details_wake_sent":"Wake-on-LAN: تم إرسال الحزمة",
 "device_type_camera":"كاميرا",
 "device_type_computer":"حاسوب",
 "device_type_console":"جهاز ألعاب",
 "device_type_media":"تلفزيون / وسائط",
 "device_type_nas":"وحدة تخزين NAS",
 "device_type_phone":"هاتف",
 "device_type_printer":"طابعة",
 "device_type_router":"راوتر",
 "device_type_smarthome":"منزل ذكي",
 "device_type_speaker":"مكبر صوت",
 "device_type_unknown":"جهاز غير معروف",
 "drawer_settings":"الإعدادات",
 "empty_category_hint":"الأدوات الخاصة بهذا القسم راح تظهر هنا.",
 "empty_category_title":"ماكو شي هنا لحد الآن",
 "eula_accept_action":"أوافق وأتابع",
 "eula_accept_checkbox":"أوافق على شروط الاتفاقية",
 "eula_accepted_note":"وافقت على الإصدار %1$d من الاتفاقية.",
 "eula_back_cd":"رجوع",
 "eula_exit_action":"خروج",
 "eula_footer":"بموافقتك تأكد أنك قرأت الاتفاقية وفهمت شروطها وتوافق عليها.",
 "eula_intro":"اقرأ الشروط كلها. ما راح يتاح التطبيق إلا بعد موافقتك عليها.",
 "eula_overline":"SL · الإصدار 1",
 "eula_section_about_body":"SL أداة تقنية لفحص أجهزتك وشبكاتك واختبارها وإدارتها. التطبيق متوفر مثل ما هو، ومو مخصص لأي نشاط مخالف للقانون.",
 "eula_section_about_title":"1. حول التطبيق",
 "eula_section_age_body":"أنت توافق على هذه الاتفاقية بإرادتك وتؤكد أنك قرأت كل شروطها. إذا ما توافق على أي بند، توقف عن استخدام التطبيق واحذفه.",
 "eula_section_age_title":"2. الموافقة على الاتفاقية",
 "eula_section_allowed_body":"مسموح تستخدم التطبيق فقط: • على الأجهزة والشبكات اللي تملكها. • على الأجهزة والشبكات اللي عندك موافقة صريحة من مالكها لفحصها أو اختبارها أو إدارتها. • وبما يتوافق ويا القوانين النافذة.",
 "eula_section_allowed_title":"3. الاستخدام المسموح",
 "eula_section_analytics_body":"بعد الموافقة على الاتفاقية، يرسل التطبيق إحصاءات تقنية مجهولة تلقائياً مثل معرّف تثبيت عشوائي وإصدار التطبيق وأندرويد وطراز الجهاز ولغة النظام ونوع الحدث ووقته. ما نخزن أسماء أو إيميلات أو عناوين IP أو مواقع أو أسماء شبكات Wi-Fi أو محتوى الإضافات أو بيانات شخصية ثانية. تُستخدم الإحصاءات لحساب عدد المستخدمين والنشاط فقط، وما تگدر توقفها بشكل منفصل عن التطبيق.",
 "eula_section_analytics_title":"9. إحصاءات مجهولة",
 "eula_section_changes_body":"يحق للمطوّر تعديل التطبيق وهذه الاتفاقية. يبدأ العمل بالإصدار الجديد من الاتفاقية عند نشره داخل التطبيق. استمرارك باستخدام التطبيق بعد التعديل يعني موافقتك على الإصدار الجديد. إذا ما توافق، لازم توقف استخدام التطبيق وتحذفه.",
 "eula_section_changes_title":"11. التعديلات وإنهاء الاتفاقية",
 "eula_section_forbidden_body":"التطبيق مو مخصص ولا يجوز استخدامه من أجل: • الدخول بدون إذن إلى أجهزة أو شبكات أو حسابات أو بيانات الآخرين. • الاختراق أو تخمين كلمات المرور أو تجاوز الحماية أو اعتراض حركة البيانات. • التشويش أو تعطيل شبكات وأجهزة الغير أو مهاجمتها. • الإضرار بالآخرين أو سرقة بياناتهم أو انتهاك خصوصيتهم أو أي نشاط مخالف للقانون. أي استخدام من هذا النوع يُعد مخالفة لهذه الاتفاقية والقوانين النافذة.",
 "eula_section_forbidden_title":"4. الاستخدام الممنوع",
 "eula_section_free_body":"التطبيق متوفر مجاناً. إذا أحد باعه إلك فغالباً تعرّضت للاحتيال. القناة الرسمية الوحيدة للمشروع هي @skyn11x_lab. المطوّر ما يستلم أي مبلغ مقابل التطبيق وما يتحمل مسؤولية شرائه من أطراف ثانية.",
 "eula_section_free_title":"10. التوزيع المجاني",
 "eula_section_indemnity_body":"يوافق المستخدم على تعويض المطوّر عن أي خسائر أو مصاريف أو غرامات أو مطالبات من أطراف ثانية تنتج بشكل مباشر أو غير مباشر عن استخدام التطبيق أو مخالفة هذه الاتفاقية.",
 "eula_section_indemnity_title":"6. التعويض",
 "eula_section_law_body":"تخضع هذه الاتفاقية للقوانين النافذة. إذا تبيّن أن أحد بنودها غير صالح، تبقى بقية البنود سارية. وماكو شي بهذه الاتفاقية يقيّد حقوق المستهلك اللي ما يسمح القانون بتقييدها.",
 "eula_section_law_title":"12. القانون المعمول به",
 "eula_section_liability_body":"إلى أقصى حد يسمح به القانون، المطوّر غير مسؤول عن أي أضرار مباشرة أو غير مباشرة أو عرضية أو خاصة أو عقابية أو خسارة أرباح أو بيانات أو تلف أجهزة أو ضرر يلحق بالغير بسبب استخدام التطبيق أو تعذّر استخدامه. وإذا ما يمكن استبعاد المسؤولية، فتكون بحدها الأدنى اللي يسمح به القانون.",
 "eula_section_liability_title":"8. حدود المسؤولية",
 "eula_section_responsibility_body":"قرار استخدام التطبيق وكل إجراء يتم من خلاله يرجع للمستخدم وحده. المستخدم يتحمل كامل المسؤولية عن تصرفاته ونتائجها والتزامه بالقوانين. المطوّر ما يشارك بتصرفات المستخدم ولا يتحكم بيها ولا يوافق عليها، وما يتحمل مسؤوليتها.",
 "eula_section_responsibility_title":"5. مسؤولية المستخدم الكاملة",
 "eula_section_warranty_body":"التطبيق متوفر مثل ما هو وحسب المتاح. المطوّر ما يضمن أنه يناسب غرضاً معيناً أو أن نتائجه دقيقة أو أن عمله مستمر بدون انقطاع أو أنه متوافق ويا كل الأجهزة أو أن استخدامه قانوني بمنطقتك. استخدامك للتطبيق يكون على مسؤوليتك.",
 "eula_section_warranty_title":"7. عدم تقديم ضمانات",
 "eula_title":"اتفاقية ترخيص المستخدم النهائي",
 "eula_version_label":"الإصدار %1$d",
 "hid_api_old":"يتطلب أندرويد 9 أو أحدث",
 "hid_bt_off":"البلوتوث مطفّي",
 "hid_bt_off_btn":"فتح الإعدادات",
 "hid_cancel":"إلغاء",
 "hid_card_desc":"لوحة مفاتيح وماوس",
 "hid_cat_all":"الكل",
 "hid_cat_cmd":"أوامر",
 "hid_cat_mine":"خاصتي",
 "hid_cat_net":"الشبكة",
 "hid_cat_sys":"النظام",
 "hid_connect":"اتصال",
 "hid_devices_empty":"ماكو أجهزة مقترنة",
 "hid_devices_hint":"اقرن الجهاز المضيف من إعدادات البلوتوث أولاً وبعدين ارجع لهنا.",
 "hid_devices_title":"الأجهزة المقترنة",
 "hid_disconnect":"قطع الاتصال",
 "hid_ducky_run":"تشغيل",
 "hid_ducky_stop":"إيقاف",
 "hid_host_hint":"أكد الاتصال من الجهاز المستلم.",
 "hid_host_manual_hint":"إذا الجهاز المضيف ما يتصل وحده، افتح البلوتوث بالجهاز المستلم واضغط على اسم جهازنا.",
 "hid_load":"تحميل",
 "hid_media_mute":"كتم الصوت",
 "hid_media_next":"المقطع التالي",
 "hid_media_play":"تشغيل",
 "hid_media_prev":"المقطع السابق",
 "hid_media_voldown":"خفض الصوت",
 "hid_media_volup":"رفع الصوت",
 "hid_mouse_left":"يسار",
 "hid_mouse_middle":"الزر الأوسط",
 "hid_mouse_right":"يمين",
 "hid_nearby_scan":"فحص",
 "hid_nearby_title":"الأجهزة القريبة",
 "hid_ok":"موافق",
 "hid_perm_text":"اسمح بالتحكم عبر البلوتوث حتى يشتغل الجهاز كلوحة مفاتيح.",
 "hid_perm_title":"مطلوب الوصول إلى البلوتوث",
 "hid_running":"جارٍ التشغيل…",
 "hid_save_script":"حفظ السكربت",
 "hid_scanning":"جارٍ الفحص…",
 "hid_script_name_hint":"اسم السكربت…",
 "hid_search":"بحث…",
 "hid_sens_cursor":"حساسية لوحة اللمس",
 "hid_service_channel_name":"خدمة لوحة مفاتيح HID",
 "hid_service_notification_text":"ملف تعريف Bluetooth HID فعّال",
 "hid_service_notification_title":"لوحة مفاتيح HID",
 "hid_settings_title":"إعدادات لوحة مفاتيح HID",
 "hid_state_connected":"متصل",
 "hid_state_connecting":"جارٍ الاتصال…",
 "hid_state_idle":"غير متصل",
 "hid_streaming":"جارٍ الإرسال",
 "hid_tab_ducky":"السكربت",
 "hid_tab_media":"الوسائط",
 "hid_tab_text":"لوحة المفاتيح",
 "hid_tab_touch":"لوحة اللمس",
 "hid_text_hint":"اكتب النص…",
 "hid_title":"لوحة مفاتيح HID",
 "hid_trackpad_hint":"اسحب لتحريك المؤشر. اضغط للنقرة اليسرى واستخدم إصبعين للنقرة اليمنى.",
 "hid_wheel":"عجلة التمرير",
 "home_detail_open":"وصف الأداة",
 "home_menu_cd":"فتح القائمة",
 "home_search_cd":"البحث عن الأدوات",
 "home_search_clear_cd":"مسح البحث",
 "home_search_close_cd":"إغلاق البحث",
 "home_search_empty_hint":"جرّب اسماً أو وصفاً آخر.",
 "home_search_empty_title":"ما لكينا شي",
 "home_search_hint":"ابحث عن الأدوات",
 "ir_add_back":"رجوع",
 "ir_add_brand":"الشركة المصنّعة",
 "ir_add_card_desc":"البحث عن جهاز تحكم",
 "ir_add_card_detail":"يساعدك تلقى جهاز تحكم حسب نوع الجهاز والشركة المصنّعة. تگدر تختبر الأزرار وتحفظ الريموت ضمن أجهزتي. وإذا ما لكيت ريموت مناسب، تگدر تضيف إشارة يدوياً.",
 "ir_add_loading":"جارٍ تحميل القائمة…",
 "ir_add_nothing":"ما لكينا أي نتيجة",
 "ir_add_nothing_hint":"غيّر عبارة البحث أو ارجع للخلف.",
 "ir_add_search_brands":"البحث عن شركة",
 "ir_add_search_types":"البحث عن نوع الجهاز",
 "ir_add_title":"إضافة ريموت",
 "ir_add_type":"نوع الجهاز",
 "ir_auto_prompt_internal":"مدمج",
 "ir_auto_prompt_text":"يتوفر مرسل الأشعة تحت الحمراء المدمج ومحوّل USB. أي واحد تريد تستخدم بهالجلسة؟",
 "ir_auto_prompt_title":"اختيار مرسل الأشعة تحت الحمراء",
 "ir_backend_auto":"تلقائي",
 "ir_backend_auto_hint":"استخدام المرسل المدمج إذا متوفر وإلا USB",
 "ir_backend_internal":"مدمج",
 "ir_backend_internal_hint":"مرسل الأشعة تحت الحمراء بالهاتف",
 "ir_backend_title":"مرسل الأشعة تحت الحمراء",
 "ir_backend_usb":"USB (تجريبي)",
 "ir_backend_usb_hint":"محوّل USB خارجي عبر OTG",
 "ir_beta_badge":"تجريبي",
 "ir_cat_acs":"مكيّفات",
 "ir_cat_audio":"أجهزة الصوت والاستقبال",
 "ir_cat_bluray":"مشغلات Blu-ray",
 "ir_cat_cable":"أجهزة استقبال الكيبل",
 "ir_cat_cameras":"كاميرات",
 "ir_cat_cd":"مشغلات CD",
 "ir_cat_consoles":"أجهزة ألعاب",
 "ir_cat_dvbt":"DVB-T",
 "ir_cat_dvd":"مشغلات DVD",
 "ir_cat_fans":"مراوح",
 "ir_cat_fireplaces":"مدافئ",
 "ir_cat_heaters":"سخّانات",
 "ir_cat_humidifiers":"أجهزة ترطيب",
 "ir_cat_lighting":"إضاءة",
 "ir_cat_misc":"متنوعة",
 "ir_cat_monitors":"شاشات",
 "ir_cat_projectors":"أجهزة عرض",
 "ir_cat_purifiers":"منقّيات هواء",
 "ir_cat_soundbars":"مكبرات صوت طولية",
 "ir_cat_speakers":"مكبرات صوت",
 "ir_cat_streaming":"أجهزة بث",
 "ir_cat_tvs":"تلفزيونات",
 "ir_cat_universal":"أجهزة تحكم شاملة",
 "ir_cat_vacuums":"مكانس كهربائية",
 "ir_cat_vcr":"مسجلات فيديو",
 "ir_cmd_aspect":"نسبة العرض",
 "ir_cmd_back":"رجوع",
 "ir_cmd_blue":"أزرق",
 "ir_cmd_brightness_down":"تقليل السطوع",
 "ir_cmd_brightness_up":"زيادة السطوع",
 "ir_cmd_channel_down":"القناة السابقة",
 "ir_cmd_channel_list":"قائمة القنوات",
 "ir_cmd_channel_up":"القناة التالية",
 "ir_cmd_color":"اللون",
 "ir_cmd_down":"أسفل",
 "ir_cmd_exit":"خروج",
 "ir_cmd_fan_auto":"تلقائي",
 "ir_cmd_forward":"تقديم سريع",
 "ir_cmd_green":"أخضر",
 "ir_cmd_guide":"دليل البرامج",
 "ir_cmd_home":"الرئيسية",
 "ir_cmd_info":"معلومات",
 "ir_cmd_input":"مصدر الإدخال",
 "ir_cmd_left":"يسار",
 "ir_cmd_menu":"القائمة",
 "ir_cmd_mode":"الوضع",
 "ir_cmd_mute":"كتم الصوت",
 "ir_cmd_next":"التالي",
 "ir_cmd_off":"إيقاف",
 "ir_cmd_ok":"موافق",
 "ir_cmd_on":"تشغيل",
 "ir_cmd_pause":"إيقاف مؤقت",
 "ir_cmd_play":"تشغيل",
 "ir_cmd_play_pause":"تشغيل / إيقاف مؤقت",
 "ir_cmd_power":"الطاقة",
 "ir_cmd_prev_channel":"القناة السابقة",
 "ir_cmd_previous":"السابق",
 "ir_cmd_record":"تسجيل",
 "ir_cmd_red":"أحمر",
 "ir_cmd_rewind":"ترجيع",
 "ir_cmd_right":"يمين",
 "ir_cmd_scene":"المشهد",
 "ir_cmd_settings":"الإعدادات",
 "ir_cmd_sleep":"السكون",
 "ir_cmd_speed_down":"أبطأ",
 "ir_cmd_speed_up":"أسرع",
 "ir_cmd_stop":"إيقاف",
 "ir_cmd_subtitles":"الترجمة النصية",
 "ir_cmd_swing":"تحريك الاتجاه",
 "ir_cmd_temp_down":"خفض الحرارة",
 "ir_cmd_temp_up":"رفع الحرارة",
 "ir_cmd_timer":"المؤقّت",
 "ir_cmd_up":"أعلى",
 "ir_cmd_volume":"مستوى الصوت",
 "ir_cmd_volume_down":"خفض الصوت",
 "ir_cmd_volume_up":"رفع الصوت",
 "ir_cmd_yellow":"أصفر",
 "ir_delete_confirm":"حذف",
 "ir_delete_text":"راح ينحذف «%1$s» من أجهزة التحكم المحفوظة.",
 "ir_delete_title":"تحذف جهاز التحكم؟",
 "ir_emu_badge":"محاكاة",
 "ir_import_default_name":"ملف الأشعة تحت الحمراء الخاص بي",
 "ir_import_done":"تم تحميل الأوامر: %1$d",
 "ir_import_empty":"ما لكينا أي إشارات بالملف",
 "ir_import_failed":"ما كدرنا نقرا الملف",
 "ir_import_file":"استيراد ملف الأشعة تحت الحمراء",
 "ir_manual_action":"إشارة مخصّصة",
 "ir_manual_address":"العنوان (hex)",
 "ir_manual_command":"الأمر (hex)",
 "ir_manual_create":"إنشاء",
 "ir_manual_default_name":"جهاز التحكم الخاص بي",
 "ir_manual_done":"تم إنشاء جهاز التحكم",
 "ir_manual_frequency":"التردد، هرتز",
 "ir_manual_invalid":"الإشارة غير معروفة",
 "ir_manual_mode_pronto":"Pronto",
 "ir_manual_mode_protocol":"البروتوكول",
 "ir_manual_mode_raw":"خام",
 "ir_manual_name":"الاسم",
 "ir_manual_name_hint":"اختياري",
 "ir_manual_protocol_hint":"NEC",
 "ir_manual_raw_hint":"المدد بالمايكروثانية، وافصل بينها بمسافة",
 "ir_manual_title":"إشارة مخصّصة",
 "ir_name_cancel":"إلغاء",
 "ir_name_hint":"اسم جهاز التحكم",
 "ir_name_rename_title":"إعادة تسمية جهاز التحكم",
 "ir_name_save":"حفظ",
 "ir_name_save_title":"إضافة إلى أجهزتي",
 "ir_no_ir_title":"ماكو مرسل أشعة تحت الحمراء",
 "ir_off_clear":"مسح",
 "ir_off_scan":"فحص",
 "ir_off_select_all":"الكل",
 "ir_off_start":"بدء",
 "ir_off_stop":"إيقاف",
 "ir_off_types":"الأجهزة",
 "ir_pair_already_saved":"جهاز التحكم هذا محفوظ مسبقاً ضمن أجهزتي.",
 "ir_pair_back":"رجوع",
 "ir_pair_empty_text":"ما لكينا إشارات تشغيل لهذه الشركة.",
 "ir_pair_empty_title":"ماكو إشارات مناسبة",
 "ir_pair_error":"ما كدرنا نرسل الإشارة",
 "ir_pair_error_hint":"تأكد من مرسل الأشعة وحاول مرة ثانية.",
 "ir_pair_exhausted_text":"جرّب شركة ثانية أو أعد الاقتران.",
 "ir_pair_exhausted_title":"ما لكينا إشارة مناسبة",
 "ir_pair_found":"تم العثور على جهاز التحكم",
 "ir_pair_found_text":"الجهاز استجاب لهذه الإشارة.",
 "ir_pair_hint":"وجّه الهاتف نحو الجهاز واضغط على «إيقاف التشغيل».",
 "ir_pair_hint_brand":"راح نجرب كل إشارات إيقاف التشغيل المختلفة لهذه الشركة.",
 "ir_pair_name":"الاسم",
 "ir_pair_name_hint":"مثلاً: تلفزيون الصالة",
 "ir_pair_no":"لا",
 "ir_pair_no_emitter":"تحتاج مرسل أشعة تحت الحمراء حتى ترسل الإشارات.",
 "ir_pair_open":"فتح جهاز التحكم",
 "ir_pair_open_no_save":"فتح بدون حفظ",
 "ir_pair_other_model":"شركة ثانية",
 "ir_pair_preparing":"جارٍ تجهيز الإشارات…",
 "ir_pair_question":"الجهاز استجاب؟",
 "ir_pair_retry":"إعادة المحاولة",
 "ir_pair_retry_send":"إعادة الإرسال",
 "ir_pair_save_open":"حفظ وفتح",
 "ir_pair_send":"إيقاف التشغيل",
 "ir_pair_sending":"جارٍ الإرسال…",
 "ir_pair_sent":"تم الإرسال",
 "ir_pair_signal":"الإشارة %1$d من %2$d",
 "ir_pair_title":"اقتران جهاز التحكم",
 "ir_pair_yes":"نعم",
 "ir_remote_delete":"حذف",
 "ir_remote_empty_text":"ما كدرنا نحمّل الأوامر لهذا الطراز.",
 "ir_remote_empty_title":"ماكو أوامر",
 "ir_remote_loading":"جارٍ تحميل الأوامر…",
 "ir_remote_more_keys":"أوامر إضافية",
 "ir_remote_ready":"جاهز",
 "ir_remote_rename":"إعادة تسمية",
 "ir_remote_save":"حفظ ضمن أجهزتي",
 "ir_remote_saved":"تم الحفظ ضمن أجهزتي",
 "ir_remote_section_climate":"التكييف",
 "ir_remote_section_features":"الميزات",
 "ir_remote_section_lighting":"الإضاءة",
 "ir_remote_section_speed":"السرعة",
 "ir_remote_sent":"تم الإرسال: %1$s",
 "ir_remote_title":"جهاز التحكم",
 "ir_remotes_add":"إضافة جهاز تحكم",
 "ir_remotes_card_desc":"أجهزة التحكم المحفوظة",
 "ir_remotes_card_detail":"هنا تنحفظ أجهزة التحكم اللي تضيفها. تگدر تفتحها أو تعيد تسميتها أو تحذفها. ما تحتاج إنترنت.",
 "ir_remotes_empty_text":"أضف جهاز تحكم حتى تتحكم بأجهزتك.",
 "ir_remotes_empty_title":"ماكو أجهزة تحكم لحد الآن",
 "ir_remotes_saved":"المحفوظة",
 "ir_remotes_title":"أجهزتي",
 "ir_settings_cd":"إعدادات إيقاف الأشعة تحت الحمراء",
 "ir_settings_gap":"الفاصل بين عمليات الفحص",
 "ir_settings_title":"إعدادات الأشعة تحت الحمراء",
 "ir_test_hint":"تحقق من الإرسال باستخدام تلفزيون أو كاميرا الهاتف.",
 "ir_test_sent":"تم إرسال الإشارة التجريبية",
 "ir_test_title":"إشارات تجريبية",
 "ir_usb_allow":"السماح باستخدام USB",
 "ir_usb_beta_warning":"وضع USB تجريبي. التوافق يعتمد على المحوّل والبرنامج الثابت.",
 "ir_usb_diag_empty":"ما لكينا محوّلات USB مدعومة للأشعة تحت الحمراء.",
 "ir_usb_diag_title":"تشخيص USB",
 "ir_usb_permission_needed":"مطلوب إذن الوصول إلى USB.",
 "ir_usb_refresh":"تحديث",
 "ir_usb_slow_warning":"الإرسال عبر USB ينتظر استجابة المحوّل وقد يكون أبطأ.",
 "ir_usb_status_connected":"متصل: %1$s",
 "ir_usb_status_none":"ما تم العثور عليه. شبّك المحوّل عبر OTG.",
 "ir_usb_status_title":"محوّل USB",
 "lan_back_cd":"رجوع",
 "lan_card_desc":"الأجهزة الموجودة على شبكتك",
 "lan_card_detail":"يعرض الأجهزة المتصلة بشبكتك المحلية مثل الراوتر والتلفزيون والكاميرات والهواتف. افتح أي جهاز حتى تشوف منافذه وتنتقل للأدوات الثانية. إذا ما ظهرت الشبكة تأكد من اتصال Wi-Fi.",
 "lan_devices_title":"الأجهزة",
 "lan_error_hint":"تأكد من الاتصال وحاول مرة ثانية.",
 "lan_error_title":"فشل الفحص",
 "lan_found":"تم العثور على: %1$d",
 "lan_limited_hint":"ممكن الشبكة تخفي بعض الأجهزة. تحقق من عزل الأجهزة وإعدادات الجدار الناري.",
 "lan_network_ip":"عنوان IP هذا",
 "lan_network_subnet":"الشبكة الفرعية",
 "lan_no_devices":"ما لكينا أجهزة لحد الآن.",
 "lan_no_devices_hint":"جرّب الفحص مرة ثانية.",
 "lan_no_network_hint":"اتصل بشبكة Wi-Fi وحاول مرة ثانية.",
 "lan_no_network_title":"ماكو شبكة محلية",
 "lan_refresh_cd":"إعادة الفحص",
 "lan_scan":"فحص",
 "lan_stop":"إيقاف",
 "lan_this_device":"هذا الجهاز",
 "lan_title":"فاحص الشبكة المحلية",
 "metal_baseline":"القراءة الأساسية",
 "metal_card_desc":"المعادن القريبة",
 "metal_card_detail":"يقيس المجال المغناطيسي بالهاتف ويتفاعل ويا المعادن أو المغناطيس. تگدر تضبط الحساسية. دقة القياس تعتمد على المستشعر الموجود بهاتفك.",
 "metal_current":"الحالي",
 "metal_detected":"تغيّر بالمجال المغناطيسي — معدن أو مغناطيس قريب",
 "metal_no_sensor":"ماكو مستشعر للمجال المغناطيسي",
 "metal_peak":"أعلى قراءة",
 "metal_sensitivity":"الحساسية",
 "metal_start":"بدء",
 "metal_status_off":"متوقف",
 "metal_status_on":"جارٍ الفحص",
 "metal_stop":"إيقاف",
 "metal_title":"كاشف المعادن",
 "metal_vibro_toggle":"اهتزاز",
 "miband_bt_off":"البلوتوث مطفّي",
 "miband_bt_open":"اضغط حتى تفتح إعدادات البلوتوث",
 "miband_card_desc":"متابعة سوار Mi Band",
 "miband_card_detail":"يتصل بأساور Mi Band من 4 إلى 7 ويعرض بيانات السوار. تگدر ترسل اهتزازات وأوامر وتفحص نبض القلب. بعض الميزات تعتمد على إصدار البرنامج الثابت.",
 "miband_commands":"الأوامر",
 "miband_data":"البيانات",
 "miband_devices":"الأجهزة",
 "miband_disconnect":"قطع الاتصال",
 "miband_dump":"عرض الخصائص",
 "miband_extra":"متقدم",
 "miband_find":"البحث عن السوار",
 "miband_hr_cont_start":"تشغيل القياس المستمر",
 "miband_hr_cont_stop":"إيقاف القياس المستمر",
 "miband_hr_measure":"قياس",
 "miband_info_refresh":"تحديث",
 "miband_log":"السجل",
 "miband_m":"%d متر",
 "miband_metric_batt":"البطارية",
 "miband_metric_cal":"السعرات الحرارية",
 "miband_metric_dist":"المسافة",
 "miband_metric_hr":"نبض القلب",
 "miband_metric_steps":"الخطوات",
 "miband_nearby_empty":"ما لكينا أي أجهزة",
 "miband_perm_allow":"سماح",
 "miband_perm_body":"اسمح بفحص أجهزة BLE والاتصال بيها حتى نعثر على الأساور ونقرأ بياناتها.",
 "miband_perm_title":"مطلوبة أذونات البلوتوث",
 "miband_pulse":"نبض القلب",
 "miband_raw_hex":"بايتات HEX…",
 "miband_raw_section":"RAW",
 "miband_raw_send":"إرسال RAW",
 "miband_raw_uuid":"معرّف الخاصية UUID…",
 "miband_refresh":"تحديث",
 "miband_row_fw":"البرنامج الثابت",
 "miband_row_hw":"المكونات المادية",
 "miband_row_mfr":"الشركة المصنّعة",
 "miband_row_model":"الطراز",
 "miband_row_serial":"الرقم التسلسلي",
 "miband_scan_cd":"فحص",
 "miband_scan_count":"تم العثور على: %d",
 "miband_scan_empty":"ما لكينا أساور. اضغط على «بحث».",
 "miband_scan_searching":"جارٍ البحث…",
 "miband_signal":"الإشارة:",
 "miband_st_auth":"جارٍ التحقق من الهوية…",
 "miband_st_conn":"جارٍ الاتصال…",
 "miband_st_connected":"متصل",
 "miband_st_error":"خطأ",
 "miband_st_need_key":"مطلوب مفتاح",
 "miband_st_off":"غير متصل",
 "miband_st_ready":"جاهز",
 "miband_st_scan":"جارٍ الفحص",
 "miband_text_hint":"النص على الشاشة…",
 "miband_text_send":"إرسال",
 "miband_title":"أدوات Mi Band",
 "miband_vib1":"اهتزاز لمدة ثانية",
 "miband_vib2":"اهتزاز لمدة ثانيتين",
 "nav_ble":"البلوتوث BLE",
 "nav_ir":"الأشعة تحت الحمراء",
 "nav_network":"الشبكة",
 "nav_other":"أخرى",
 "nav_plugins":"الإضافات",
 "onboarding_long_press":"اضغط باستمرار على بطاقة الأداة حتى تعرف شنو تسوي.",
 "onboarding_tip":"نصيحة",
 "phone_back_cd":"رجوع",
 "phone_batt_src_ac":"على الشاحن الكهربائي",
 "phone_batt_src_usb":"على USB",
 "phone_batt_src_wireless":"شاحن لاسلكي",
 "phone_batt_status_charging":"قيد الشحن",
 "phone_batt_status_discharging":"البطارية تستهلك الشحن",
 "phone_batt_status_full":"مشحونة بالكامل",
 "phone_batt_status_idle":"مو قيد الشحن",
 "phone_batt_status_unknown":"غير معروف",
 "phone_card_desc":"مكونات الهاتف والذاكرة",
 "phone_card_detail":"يجمع معلومات عن مكونات الهاتف والشاشة والبطارية والذاكرة. يفيدك حتى تراجع المواصفات بسرعة أو تفحص الجهاز. ما يرسل أي بيانات لأي مكان.",
 "phone_field_batt_capacity":"سعة البطارية",
 "phone_field_batt_charge":"الشحن الحالي",
 "phone_field_batt_current":"التيار الحالي",
 "phone_field_batt_cycles":"دورات الشحن",
 "phone_field_batt_level":"مستوى الشحن",
 "phone_field_batt_status":"الحالة",
 "phone_field_batt_temp":"درجة الحرارة",
 "phone_field_batt_voltage":"الفولتية",
 "phone_field_board":"اللوحة",
 "phone_field_build":"إصدار النظام",
 "phone_field_cores":"أنوية المعالج",
 "phone_field_device_name":"اسم الجهاز",
 "phone_field_display_dpi":"كثافة البكسلات",
 "phone_field_display_freq":"معدل التحديث",
 "phone_field_display_res":"دقة الشاشة",
 "phone_field_freq":"أعلى تردد",
 "phone_field_gles":"إصدار GLES",
 "phone_field_gpu":"معالج الرسوميات GPU",
 "phone_field_kernel":"النواة",
 "phone_field_manufacturer":"الشركة المصنّعة",
 "phone_field_model":"الطراز",
 "phone_field_os":"نظام التشغيل",
 "phone_field_patch":"تصحيح الأمان",
 "phone_field_ram":"الذاكرة العشوائية RAM",
 "phone_field_ram_free":"الذاكرة العشوائية المتوفرة",
 "phone_field_soc":"الشريحة (SoC)",
 "phone_field_soc_vendor":"الشركة المصنّعة للشريحة",
 "phone_field_storage":"مساحة التخزين",
 "phone_field_storage_free":"المساحة المتوفرة",
 "phone_field_webview":"عارض WebView",
 "phone_screen_title":"مواصفات الهاتف",
 "phone_sec_battery":"البطارية",
 "phone_sec_display":"الشاشة",
 "phone_sec_general":"عام",
 "phone_sec_memory":"الذاكرة",
 "phone_sec_soc":"المعالج",
 "phone_sec_system":"النظام",
 "phone_title":"مواصفات الهاتف",
 "phone_unit_c":"°م",
 "phone_unit_dpi":"نقطة/بوصة",
 "phone_unit_gb":"GB",
 "phone_unit_ghz":"GHz",
 "phone_unit_hz":"Hz",
 "phone_unit_ma":"mA",
 "phone_unit_mah":"mAh",
 "phone_unit_mhz":"MHz",
 "phone_unit_v":"V",
 "photo_card_desc":"معلومات الصورة",
 "photo_card_detail":"يعرض المعلومات اللي خزنتها الكاميرا داخل الملف مثل الطراز والتاريخ وإعدادات التصوير وموقع GPS. إذا الصورة بيها إحداثيات تگدر تفتح المكان على الخريطة. يدعم الصور الموجودة بالمعرض.",
 "photo_data_title":"بيانات الصورة",
 "photo_date":"تاريخ الالتقاط",
 "photo_error":"تعذّرت قراءة معلومات الصورة",
 "photo_flash":"الفلاش",
 "photo_focal":"البعد البؤري",
 "photo_gps_warning_text":"الملف يحتوي على إحداثيات مكان التصوير. انتبه قبل مشاركته.",
 "photo_gps_warning_title":"تم العثور على موقع GPS بالصورة!",
 "photo_latitude":"خط العرض",
 "photo_longitude":"خط الطول",
 "photo_make":"الشركة المصنّعة",
 "photo_model":"الطراز",
 "photo_open_map":"فتح على الخريطة",
 "photo_orientation":"الاتجاه",
 "photo_pick_gallery":"اختيار من المعرض",
 "photo_size":"الدقة",
 "photo_software":"البرنامج",
 "photo_title":"معلومات الصورة",
 "hid_perm_btn":"سماح",
 "ble_jam_stop_cd":"إيقاف",
}

SKIP_KEYS = {"package","versionCode","versionName","minSdkVersion","targetSdkVersion",
 "compileSdkVersion","platformBuildVersionCode","platformBuildVersionName"}
SKIP_RE = [
 r"^https?://", r"^wss?://", r"^ftp://", r"^data:", r"^file:",
 r"^@[+*]?(?:string|drawable|mipmap|color|style|id|layout|xml)/",
 r"^\?attr/", r"^#(?:[0-9a-fA-F]{3,8})$", r"^\d+(?:\.\d+)?$",
 r"^[A-Z0-9_./:+-]{2,}$", r"^[a-zA-Z0-9_.-]+\.(?:png|jpg|webp|ttf|otf|json|ir)$",
 r"^[a-zA-Z][a-zA-Z0-9+.-]*://",
]
TOKEN_RE = re.compile(r"(%(?:\d+\$)?[sdfox]|\\n|\\t|\\r|\\\\|\$\{[^}]+\}|<[^>]+>|https?://[^\s]+|@[a-zA-Z0-9_./+-]+|\{[^}]+\})")
CACHE = {}
TRANSLATED = []
SKIPPED = []
ERRORS = []

def has_arabic(s):
 return any("\u0600" <= c <= "\u06ff" for c in s)

def protect_tokens(s):
 tokens=[]
 def sub(m):
  key=f"ZXQPROTECTED{len(tokens)}QXZ"
  tokens.append((key,m.group(0)))
  return key
 return TOKEN_RE.sub(sub,s),tokens

def unprotect(s,tokens):
 for k,v in tokens: s=s.replace(k,v)
 return s

def google_translate(s):
 protected,tokens=protect_tokens(s)
 params=urllib.parse.urlencode({"client":"gtx","sl":"auto","tl":"ar","dt":"t","q":protected})
 url="https://translate.googleapis.com/translate_a/single?"+params
 req=urllib.request.Request(url,headers={"User-Agent":"Mozilla/5.0"})
 with urllib.request.urlopen(req,timeout=18) as response:
  data=json.loads(response.read().decode("utf-8"))
 result="".join(part[0] for part in data[0] if part and part[0])
 return unprotect(result,tokens)

def should_skip(s):
 v=s.strip()
 if len(v)<2 or has_arabic(v): return True
 if any(re.match(p,v) for p in SKIP_RE): return True
 if "\\u" in v or v.startswith("<?xml"): return True
 return False

def translate_value(value, key=None):
 if key and key in KEY_TRANSLATIONS:
  return KEY_TRANSLATIONS[key]
 if not value or should_skip(value): return value
 stripped=value.strip()
 if stripped in TRANSLATIONS:
  return value.replace(stripped,TRANSLATIONS[stripped])
 # No machine translation: leave unknown strings unchanged and record them
 # so they can be translated deliberately in a reviewed Arabic dictionary.
 SKIPPED.append(stripped)
 return value

def process_values_xml(path):
 count=0
 try:
  tree=ET.parse(path); root=tree.getroot(); changed=False
  for elem in root.iter():
   if elem.tag in ("string","item") and elem.get("translatable","true")!="false":
    key=elem.get("name","")
    if key in SKIP_KEYS: continue
    old=elem.text or ""
    new=translate_value(old,key)
    if new!=old: elem.text=new; changed=True; count+=1
   elif elem.tag=="plurals":
    for item in elem.findall("item"):
     old=item.text or ""; new=translate_value(old)
     if new!=old: item.text=new; changed=True; count+=1
   elif elem.tag=="string-array":
    for item in elem.findall("item"):
     old=item.text or ""; new=translate_value(old)
     if new!=old: item.text=new; changed=True; count+=1
  if changed:
   ET.indent(tree,space="    ")
   tree.write(path,encoding="utf-8",xml_declaration=True)
 except Exception as exc: ERRORS.append((str(path),str(exc)))
 return count

TEXT_ATTRS={"text","hint","contentDescription","label","title","summary","textOn","textOff","dialogTitle","prompt"}
def process_layout_xml(path):
 try:
  tree=ET.parse(path); root=tree.getroot(); changed=False; count=0
  for elem in root.iter():
   for attr,val in list(elem.attrib.items()):
    local=attr.split("}")[-1].split(":")[-1]
    if local in TEXT_ATTRS:
     new=translate_value(val)
     if new!=val: elem.set(attr,new); changed=True; count+=1
   if elem.tag in ("item","string") and elem.text and elem.text.strip():
    new=translate_value(elem.text)
    if new!=elem.text: elem.text=new; changed=True; count+=1
  if changed:
   ET.indent(tree,space="    ")
   tree.write(path,encoding="utf-8",xml_declaration=True)
  return count
 except Exception as exc:
  ERRORS.append((str(path),str(exc))); return 0

def process_smali(smali_dirs):
 count=0
 pattern=re.compile(r'(?m)^(\\s*const-string(?:/jumbo)?\\s+[^,]+,\\s*")((?:[^"\\\\]|\\\\.)*)(")')
 files=[p for directory in smali_dirs for p in directory.rglob("*.smali")]
 def process_one(path):
  local_count=0
  try:
   original=path.read_text(encoding="utf-8",errors="replace")
   def repl(m):
    nonlocal local_count
    old=m.group(2)
    if should_skip(old): return m.group(0)
    new=translate_value(old)
    if new!=old:
     local_count+=1
     return m.group(1)+new+m.group(3)
    return m.group(0)
   updated=pattern.sub(repl,original)
   if updated!=original: path.write_text(updated,encoding="utf-8")
  except Exception as exc: ERRORS.append((str(path),str(exc)))
  return local_count
 workers=max(4,min(24,int(os.environ.get("LOCALIZE_WORKERS","12"))))
 with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
  count=sum(pool.map(process_one,files))
 return count

def main():
 if len(sys.argv)<2:
  print("Usage: python3 scripts/localize_arabic.py <decoded_apk_dir>"); sys.exit(2)
 root=Path(sys.argv[1])
 if not root.is_dir(): raise SystemExit(f"Decoded APK directory not found: {root}")
 res=root/"res"; total=0
 if res.exists():
  # Build Arabic resources from the default resource set, then translate them.
  base=res/"values"; ar=res/"values-ar"
  source_base=res/"values-en" if (res/"values-en").exists() else base
  ar.mkdir(exist_ok=True)
  if source_base.exists():
   # Copy only translatable resources. Non-localized attrs/public/styles files
   # must not be duplicated into values-ar or aapt2 reports conflicts.
   for source in source_base.glob("*.xml"):
    try:
     tree=ET.parse(source); original=tree.getroot()
     root_xml=ET.Element(original.tag, original.attrib)
     for child in list(original):
      tag=child.tag.split("}")[-1]
      if tag in ("string","plurals","string-array","array"):
       root_xml.append(child)
      elif tag=="item" and child.get("type") in ("string","array"):
       root_xml.append(child)
     if len(root_xml):
      ET.ElementTree(root_xml).write(ar/source.name,encoding="utf-8",xml_declaration=True)
    except Exception as exc:
     ERRORS.append((str(source),str(exc)))
  # Translate Arabic resources and default resources. Default resources remain
  # as a fallback only when Android cannot select Arabic.
  xml_files=list(res.rglob("*.xml"))
  values_files=[p for p in xml_files if p.parent.name.startswith("values")]
  layout_files=[p for p in xml_files if p not in values_files and any(x in p.parts for x in ("layout","menu","xml","navigation"))]
  workers=max(4,min(24,int(os.environ.get("LOCALIZE_WORKERS","12"))))
  # Translate independent resource files concurrently to reduce network wait.
  with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
   total+=sum(pool.map(process_values_xml,values_files))
   total+=sum(pool.map(process_layout_xml,layout_files))
  # Remove only locale-qualified language folders, preserving values/, values-night,
  # values-vNN, and all non-locale resource directories.
  locale=re.compile(r"^values-([a-z]{2,3})(?:-r[A-Z]{2})?$")
  for d in list(res.iterdir()):
   if d.is_dir():
    m=locale.match(d.name)
    if m and m.group(1)!="ar": shutil.rmtree(d)
 manifest=root/"AndroidManifest.xml"
 if manifest.exists():
  text=manifest.read_text(encoding="utf-8")
  if "android:supportsRtl" not in text:
   text=text.replace("<application","<application android:supportsRtl=\"true\"",1)
  if "android:localeConfig" not in text and "localeConfig" not in text:
   text=text.replace("<application","<application android:localeConfig=\"@xml/locales_config\"",1)
  manifest.write_text(text,encoding="utf-8")
  xml=root/"res/xml"; xml.mkdir(parents=True,exist_ok=True)
  (xml/"locales_config.xml").write_text('<?xml version="1.0" encoding="utf-8"?>\n<locale-config xmlns:android="http://schemas.android.com/apk/res/android"><locale android:name="ar"/></locale-config>\n',encoding="utf-8")
 smali_count=process_smali(list(root.glob("smali*")))
 report=root.parent/"localization_report.txt"
 lines=["SL 2.2 — تقرير التعريب","="*45,f"Translated resource values/layout attributes: {total}",f"Translated Smali literals: {smali_count}",f"Unique translated strings: {len(TRANSLATED)}",f"Untranslated strings: {len(SKIPPED)}",f"Errors: {len(ERRORS)}",""]
 lines += ["TRANSLATED:"]+[f"- {a} => {b}" for a,b in TRANSLATED]
 lines += ["UNTRANSLATED (review required):"]+[f"- {s}" for s in SKIPPED]
 lines += ["ERRORS:"]+[f"- {a}: {b}" for a,b in ERRORS]
 report.write_text("\n".join(lines),encoding="utf-8")
 print(f"Arabic localization finished: {total} XML/layout changes + {smali_count} Smali changes.")
 print(f"Unique translations: {len(TRANSLATED)} | untranslated: {len(SKIPPED)} | errors: {len(ERRORS)}")
 print(f"Report: {report}")
 if ERRORS: print("WARNING: inspect localization_report.txt before release.")

if __name__=="__main__": main()
