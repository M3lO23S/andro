#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔══════════════════════════════════════════════════╗
║         Android Device Manager - ADB Tool        ║
║         أداة إدارة أجهزة الأندرويد    dev : moshta3el      ║
╚══════════════════════════════════════════════════╝
الاستخدام: python3 android_manager.py
المتطلبات: adb, scrcpy, python3
"""

import subprocess
import sys
import os
import time
from datetime import datetime

# ── الألوان ──────────────────────────────────────
R  = "\033[91m"
G  = "\033[92m"
Y  = "\033[93m"
B  = "\033[94m"
M  = "\033[95m"
C  = "\033[96m"
W  = "\033[97m"
DIM = "\033[2m"
RESET = "\033[0m"
BOLD  = "\033[1m"


def clear():
    os.system("clear")


def run(cmd, capture=True):
    """تشغيل أمر shell وإرجاع الناتج."""
    try:
        result = subprocess.run(
            cmd, shell=True,
            stdout=subprocess.PIPE if capture else None,
            stderr=subprocess.PIPE if capture else None,
            text=True
        )
        return result.stdout.strip(), result.returncode
    except Exception as e:
        return str(e), 1


def check_adb():
    """التحقق من تثبيت ADB."""
    out, code = run("which adb")
    if code != 0 or not out:
        print(f"\n{R}[✗] ADB غير مثبت!{RESET}")
        print(f"{Y}    تثبيته: {W}sudo apt install adb{RESET}\n")
        sys.exit(1)


def check_scrcpy():
    """التحقق من تثبيت scrcpy."""
    out, code = run("which scrcpy")
    return code == 0


def banner():
    clear()
    print(f"""{C}{BOLD}
╔══════════════════════════════════════════════════════════╗
║                                                          ║
║      📱  Android Device Manager  📱                      ║
║         أداة إدارة أجهزة الأندرويد                      ║
║                                                          ║
║   الاستخدام الشرعي والأخلاقي فقط                        ║
║   For Legal and Ethical Use Only                         ║
║                                                          ║
╚══════════════════════════════════════════════════════════╝{RESET}
""")


def wait_for_device():
    """انتظار اتصال الجهاز."""
    banner()
    print(f"{Y}[⟳] انتظار اتصال الجهاز عبر USB...{RESET}")
    print(f"{DIM}    تأكد من تفعيل 'USB Debugging' في إعدادات المطور{RESET}\n")

    spinner = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    i = 0
    while True:
        out, _ = run("adb devices")
        lines = [l for l in out.splitlines() if "\t" in l and "offline" not in l]
        if lines:
            device_id = lines[0].split("\t")[0]
            print(f"\r{G}[✔] تم الاتصال بالجهاز: {W}{device_id}{RESET}        ")
            time.sleep(1)
            return device_id
        print(f"\r{Y}[{spinner[i % len(spinner)]}] في انتظار الجهاز... اضغط Ctrl+C للخروج{RESET}", end="")
        time.sleep(0.15)
        i += 1


def get_device_info(device_id):
    """جلب معلومات الجهاز."""
    props = {
        "اسم الجهاز"        : "ro.product.model",
        "الشركة المصنعة"    : "ro.product.manufacturer",
        "الماركة"           : "ro.product.brand",
        "إصدار الأندرويد"   : "ro.build.version.release",
        "مستوى API"         : "ro.build.version.sdk",
        "رقم البناء"        : "ro.build.display.id",
        "المعالج"           : "ro.product.cpu.abi",
        "Serial Number"     : "ro.serialno",
    }

    banner()
    print(f"{C}{BOLD}═══════════════ معلومات الجهاز ═══════════════{RESET}\n")

    for label, prop in props.items():
        val, _ = run(f"adb -s {device_id} shell getprop {prop}")
        val = val if val else "غير متاح"
        print(f"  {Y}{label:<22}{RESET}: {W}{val}{RESET}")

    # الشاشة
    wm, _ = run(f"adb -s {device_id} shell wm size")
    density, _ = run(f"adb -s {device_id} shell wm density")
    print(f"\n  {Y}{'دقة الشاشة':<22}{RESET}: {W}{wm.replace('Physical size: ','')}{RESET}")
    print(f"  {Y}{'كثافة البكسل':<22}{RESET}: {W}{density.replace('Physical density: ','')}{RESET}")

    # البطارية
    bat, _ = run(f"adb -s {device_id} shell dumpsys battery | grep level")
    bat_status, _ = run(f"adb -s {device_id} shell dumpsys battery | grep status")
    if bat:
        level = bat.split(":")[-1].strip()
        status = bat_status.split(":")[-1].strip()
        status_txt = "يشحن 🔌" if status == "2" else "لا يشحن 🔋"
        print(f"\n  {Y}{'البطارية':<22}{RESET}: {G}{level}%{RESET} - {status_txt}")

    # مساحة التخزين
    print(f"\n{C}{BOLD}═══════════════ التخزين ═══════════════{RESET}")
    storage, _ = run(f"adb -s {device_id} shell df /sdcard | tail -1")
    if storage:
        parts = storage.split()
        if len(parts) >= 5:
            try:
                total = int(parts[1]) // 1024
                used  = int(parts[2]) // 1024
                free  = int(parts[3]) // 1024
                print(f"\n  {Y}الكلي  {RESET}: {W}{total} MB{RESET}")
                print(f"  {Y}المستخدم{RESET}: {R}{used} MB{RESET}")
                print(f"  {Y}المتاح {RESET}: {G}{free} MB{RESET}")
            except:
                pass

    print(f"\n{DIM}{'─'*46}{RESET}")
    input(f"\n{DIM}اضغط Enter للرجوع...{RESET}")


def pull_photos(device_id):
    """نسخ الصور من الجهاز."""
    banner()
    print(f"{C}{BOLD}═══════════════ نسخ الصور ═══════════════{RESET}\n")

    save_dir = f"./android_photos_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    os.makedirs(save_dir, exist_ok=True)

    paths = ["/sdcard/DCIM/", "/sdcard/Pictures/", "/sdcard/Screenshots/"]

    print(f"{Y}[*] مسارات البحث:{RESET}")
    for p in paths:
        print(f"    {DIM}{p}{RESET}")

    print(f"\n{Y}[*] جارٍ نسخ الصور إلى: {W}{save_dir}/{RESET}\n")

    total = 0
    for path in paths:
        # عد الملفات أولاً
        count_out, _ = run(f"adb -s {device_id} shell ls '{path}' 2>/dev/null | wc -l")
        count = count_out.strip()
        if count and count != "0":
            print(f"  {G}[→]{RESET} نسخ من {path} ({count} عنصر)...")
            _, code = run(f"adb -s {device_id} pull '{path}' '{save_dir}/' 2>&1", capture=False)
            if code == 0:
                total += 1

    # عد الملفات المنسوخة
    copied, _ = run(f"find '{save_dir}' -type f | wc -l")
    print(f"\n{G}[✔] تم النسخ! عدد الملفات: {W}{copied.strip()}{RESET}")
    print(f"{G}[✔] المجلد: {W}{os.path.abspath(save_dir)}/{RESET}")

    print(f"\n{DIM}{'─'*46}{RESET}")
    input(f"\n{DIM}اضغط Enter للرجوع...{RESET}")


def pull_files(device_id):
    """نسخ ملفات مخصصة من الجهاز."""
    banner()
    print(f"{C}{BOLD}═══════════════ نسخ الملفات ═══════════════{RESET}\n")

    print(f"{Y}المسارات الشائعة:{RESET}")
    common = {
        "1": ("/sdcard/",           "كل بطاقة SD"),
        "2": ("/sdcard/Download/",  "التنزيلات"),
        "3": ("/sdcard/Documents/", "المستندات"),
        "4": ("/sdcard/WhatsApp/",  "واتساب"),
        "5": ("custom",             "مسار مخصص"),
    }
    for k, (path, label) in common.items():
        print(f"  {Y}[{k}]{RESET} {label:<20} {DIM}{path if path != 'custom' else ''}{RESET}")

    print()
    choice = input(f"{W}اختر [{'/'.join(common.keys())}]: {RESET}").strip()

    if choice not in common:
        print(f"{R}[✗] اختيار غير صحيح{RESET}")
        time.sleep(1)
        return

    if choice == "5":
        src_path = input(f"{W}أدخل المسار على الجهاز: {RESET}").strip()
    else:
        src_path, _ = common[choice]

    save_dir = f"./android_files_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
    os.makedirs(save_dir, exist_ok=True)

    print(f"\n{Y}[*] جارٍ النسخ من: {W}{src_path}{RESET}")
    print(f"{Y}[*] الحفظ في: {W}{save_dir}/{RESET}\n")

    run(f"adb -s {device_id} pull '{src_path}' '{save_dir}/' 2>&1", capture=False)

    copied, _ = run(f"find '{save_dir}' -type f | wc -l")
    print(f"\n{G}[✔] اكتمل! عدد الملفات: {W}{copied.strip()}{RESET}")
    print(f"{G}[✔] المجلد: {W}{os.path.abspath(save_dir)}/{RESET}")

    print(f"\n{DIM}{'─'*46}{RESET}")
    input(f"\n{DIM}اضغط Enter للرجوع...{RESET}")


def mirror_screen(device_id):
    """عرض شاشة الهاتف على الشاشة."""
    banner()
    print(f"{C}{BOLD}═══════════════ عرض الشاشة ═══════════════{RESET}\n")

    if not check_scrcpy():
        print(f"{R}[✗] scrcpy غير مثبت!{RESET}")
        print(f"{Y}    تثبيته: {W}sudo apt install scrcpy{RESET}\n")
        input(f"{DIM}اضغط Enter للرجوع...{RESET}")
        return

    print(f"{Y}[*] جارٍ فتح عرض الشاشة...{RESET}")
    print(f"{DIM}    أغلق نافذة scrcpy للرجوع للقائمة{RESET}\n")

    opts = "--window-title 'Android Screen Mirror' --turn-screen-off"
    subprocess.run(f"scrcpy -s {device_id} {opts}", shell=True)

    print(f"\n{G}[✔] تم إغلاق عرض الشاشة{RESET}")
    time.sleep(1)


def take_screenshot(device_id):
    """أخذ لقطة شاشة من الهاتف."""
    banner()
    print(f"{C}{BOLD}═══════════════ لقطة الشاشة ═══════════════{RESET}\n")

    filename = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
    remote   = f"/sdcard/{filename}"
    local    = f"./{filename}"

    print(f"{Y}[*] جارٍ التقاط الشاشة...{RESET}")
    run(f"adb -s {device_id} shell screencap -p '{remote}'")
    time.sleep(0.5)
    run(f"adb -s {device_id} pull '{remote}' '{local}'")
    run(f"adb -s {device_id} shell rm '{remote}'")

    if os.path.exists(local):
        print(f"{G}[✔] تم الحفظ: {W}{os.path.abspath(local)}{RESET}")
        # فتح الصورة تلقائياً
        run(f"eog '{local}' &")
    else:
        print(f"{R}[✗] فشل التقاط الشاشة{RESET}")

    print(f"\n{DIM}{'─'*46}{RESET}")
    input(f"\n{DIM}اضغط Enter للرجوع...{RESET}")


def list_apps(device_id):
    """عرض التطبيقات المثبتة."""
    banner()
    print(f"{C}{BOLD}═══════════════ التطبيقات المثبتة ═══════════════{RESET}\n")

    print(f"{Y}[1]{RESET} تطبيقات المستخدم فقط")
    print(f"{Y}[2]{RESET} جميع التطبيقات")
    print()
    ch = input(f"{W}اختر [1/2]: {RESET}").strip()

    flag = "-3" if ch == "1" else ""
    out, _ = run(f"adb -s {device_id} shell pm list packages {flag}")
    apps = [line.replace("package:", "").strip() for line in out.splitlines() if line.strip()]

    print(f"\n{G}[✔] عدد التطبيقات: {W}{len(apps)}{RESET}\n")
    for i, app in enumerate(apps, 1):
        print(f"  {DIM}{i:>4}.{RESET} {W}{app}{RESET}")

    print(f"\n{DIM}{'─'*46}{RESET}")
    input(f"\n{DIM}اضغط Enter للرجوع...{RESET}")


def main_menu(device_id):
    """القائمة الرئيسية."""
    while True:
        banner()
        # معلومات مختصرة عن الجهاز
        model, _   = run(f"adb -s {device_id} shell getprop ro.product.model")
        android, _ = run(f"adb -s {device_id} shell getprop ro.build.version.release")
        bat, _     = run(f"adb -s {device_id} shell dumpsys battery | grep level")
        bat_lvl    = bat.split(":")[-1].strip() if bat else "?"

        print(f"  {DIM}الجهاز المتصل:{RESET} {G}{model}{RESET}  |  "
              f"{DIM}أندرويد {RESET}{W}{android}{RESET}  |  "
              f"{DIM}بطارية:{RESET} {G}{bat_lvl}%{RESET}\n")
        print(f"  {DIM}{'─'*50}{RESET}\n")

        options = [
            (f"{C}ℹ{RESET}", "معلومات الجهاز",       get_device_info),
            (f"{M}📸{RESET}", "نسخ الصور",             pull_photos),
            (f"{B}📁{RESET}", "نسخ الملفات",           pull_files),
            (f"{Y}🖥{RESET}",  "عرض الشاشة (scrcpy)",  mirror_screen),
            (f"{G}📷{RESET}", "لقطة شاشة",             take_screenshot),
            (f"{R}📦{RESET}", "التطبيقات المثبتة",     list_apps),
        ]

        for i, (icon, label, _) in enumerate(options, 1):
            print(f"    {icon} {Y}[{i}]{RESET}  {W}{label}{RESET}")

        print(f"\n    {R}[0]{RESET}  {DIM}خروج{RESET}\n")
        print(f"  {DIM}{'─'*50}{RESET}")

        choice = input(f"\n  {W}اختر الخيار: {RESET}").strip()

        if choice == "0":
            print(f"\n{G}وداعاً! 👋{RESET}\n")
            sys.exit(0)
        elif choice.isdigit() and 1 <= int(choice) <= len(options):
            options[int(choice) - 1][2](device_id)
        else:
            print(f"{R}[✗] اختيار غير صحيح{RESET}")
            time.sleep(0.8)


if __name__ == "__main__":
    try:
        check_adb()
        device_id = wait_for_device()
        main_menu(device_id)
    except KeyboardInterrupt:
        print(f"\n\n{Y}[!] تم الإيقاف بواسطة المستخدم{RESET}\n")
        sys.exit(0)
