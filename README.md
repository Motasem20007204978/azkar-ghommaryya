# أذكار الشاذلية

تطبيق أذكار وأوراد الطريقة الشاذلية العلية — مبني بـ Python / Flet.

---

## المتطلبات

- Python 3.13+
- [uv](https://docs.astral.sh/uv/) — مدير الحزم والبيئات الافتراضية

---

## التثبيت والتشغيل

```bash
# 1. استنساخ المشروع
git clone <repo-url>
cd azkar-app

# 2. تثبيت التبعيات (uv يُنشئ .venv تلقائياً)
uv sync

# 3. تشغيل التطبيق
uv run python main.py
```

### تثبيت تبعيات التطوير (أدوات إنشاء الأصول)

```bash
uv sync --group dev
```

---

## هيكل المشروع

```
azkar-app/
├── pyproject.toml              ← تعريف المشروع والتبعيات (uv)
├── uv.lock                     ← ملف القفل
├── main.py                     ← نقطة الدخول (ft.run) — يضيف src/ إلى sys.path
├── assets/
│   ├── fonts/
│   │   ├── Amiri-Regular.ttf
│   │   └── Amiri-Bold.ttf
│   ├── icons/
│   └── images/
├── tools/                      ← أدوات توليد الأصول (dev فقط)
│
└── src/
    ├── core/                   ← أدوات مشتركة (بدون منطق أعمال)
    │   ├── arabic.py           ← ar(), ar_num() — تمرير مباشر (Flutter يشكّل العربية تلقائياً)
    │   └── theme.py            ← الألوان، مسارات الأصول، أسماء الخطوط
    │
    ├── data/                   ← محتوى ثابت (قوائم الأذكار والأوراد)
    │   ├── azkar.py            ← أذكار الصباح / المساء / معقبات الصلاة
    │   ├── wird.py             ← الورد اليومي، الوظيفة الشاذلية، الورد العام
    │   └── content.py          ← الحِكَم، الأدعية، أقسام الجمعة
    │
    ├── domain/                 ← منطق الأعمال (بدون كود واجهة)
    │   ├── dhikr.py            ← DhikrSession — تتبع العداد والتقدم
    │   ├── favorites.py        ← FavoritesRepository — حفظ المفضلة (JSON)
    │   ├── tasbih_stats.py     ← TasbihStatsRepository — إحصائيات المسبحة اليومية
    │   ├── _storage.py         ← مخزن JSON بسيط (بديل Flet-native لـ Kivy JsonStore)
    │   └── prayer.py           ← PrayerSchedule — حساب أوقات الصلاة عبر adhanpy
    │
    └── presentation/
        ├── controls/
        │   ├── cards.py         ← PrayerCard, WirdCard, HikmaCard
        │   └── nav.py           ← build_nav_bar, build_top_bar, go()
        └── views/
            ├── splash.py        ← شاشة البداية
            ├── home.py          ← الرئيسية (صلاة + ورد + حكمة + وصول سريع + قائمة جانبية)
            └── tasbih.py        ← المسبحة الرقمية
```

الشاشات المتبقية (قائمة الأذكار، الأوراد، الأدعية، الأحزاب، المفضلة، أوقات
الصلاة، الإعدادات) لم تُنقل بعد إلى Flet؛ التنقل إليها يعرض شاشة مؤقتة
"لم يُنقل بعد" ريثما يتم نقلها تدريجياً.

---

## الخط

يستخدم التطبيق خط **Amiri** (أميري) من Google Fonts لعرض النصوص العربية.
يشكّل Flutter (محرك عرض Flet) الحروف العربية ويرتبها باتجاه RTL تلقائياً، بخلاف
Kivy الذي كان يتطلب `arabic-reshaper` + `python-bidi` يدوياً.

---

## ملاحظات تقنية

- **أوقات الصلاة** — تُحسب يومياً لمدينة غزة عبر مكتبة `adhanpy` (طريقة
  Egyptian + مذهب Shafi) مع تعديلات دقيقة لمطابقة تقويم أوقاف غزة.
- **الفضليات وإحصائيات المسبحة** — تُحفظ في ملفات JSON تحت مجلد بيانات
  المستخدم (`FLET_APP_STORAGE_DATA` عند التغليف، أو `~/.azkar_app` أثناء
  التطوير) عبر `domain/_storage.py`.
- **arabic-reshaper / python-bidi** — لم تعد مطلوبتين لتشغيل التطبيق؛ ما
  زالتا ضمن تبعيات التطوير فقط لاستخدامهما في `tools/relabel_buttons.py`.
