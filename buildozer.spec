[app]

# (str) Title of your application
title = أذكار الشاذلية

# (str) Package name
package.name = azkarshadhiliyya

# (str) Package domain (needed for android/ios packaging)
package.domain = org.shadhiliyya

# (str) Source code where the main.py live
source.dir = .

# (list) Source files to include (let empty to include all the files)
source.include_exts = py, png, ttf, json

# (str) Application versioning
version = 0.1.0

# (list) Application requirements
requirements = python3, kivy==2.3.1, kivymd==1.2.0, adhanpy==1.0.5, arabic-reshaper==3.0.1, python-bidi==0.6.11, pillow==12.2.0, requests==2.34.2, certifi, charset-normalizer, idna, urllib3

# (list) المجلدات التي يجب استبعادها تماماً من الحزم
# قمنا باستبعاد مجلد البيئة الافتراضية لـ uv، ومجلدات الكاش، ومجلدات buildozer المؤقتة
source.exclude_dirs = .venv, venv, bin, .pytest_cache, .git, __pycache__, tools, .qodo

# (list) ملفات محددة يجب تجنب حزمها
# استبعاد ملف التوليد وقرص التكوين الخاص بـ uv لتقليل الحجم
source.exclude_files = requirements.txt, pyproject.toml, uv.lock, .gitignore

# (str) Presplash of the application
presplash.filename = %(source.dir)s/assets/images/splash.png

# (str) Icon of the application
#icon.filename = %(source.dir)s/assets/icon.png

# (str) Supported orientation (one of landscape, sensorLandscape, portrait or all)
orientation = portrait

# (list) صلاحيات الأندرويد المطلوبة
# تشمل الوصول للإنترنت، واستخدام المنبهات، وإرسال الإشعارات (لأندرويد 13 فما فوق)
android.permissions = INTERNET, SCHEDULE_EXACT_ALARM, POST_NOTIFICATIONS

android.archs = arm64-v8a

# (bool) تفعيل التحميل غير المتزامن لشاشة التمهيد
android.async_imgload = True

# (int) Target Android API, should be as high as possible.
android.api = 34

# (int) Minimum API your APK / AAB will support.
android.minapi = 24

[buildozer]

# (int) Log level (0 = error only, 1 = info, 2 = debug (with command output))
log_level = 2

# (int) Display warning if buildozer is run as root (0 = False, 1 = True)
warn_on_root = 1
