# زاد الذاكر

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
uv sync --group assets
```

---

## هيكل المشروع

```
azkar-app/
├── main.py                 ← نقطة الدخول والتنقل
├── pyproject.toml          ← الإصدار والتبعيات وإعدادات أندرويد
├── assets/
│   ├── content/v2/         ← menu.json (القائمة الجانبية) وملف لكل قسم
│   ├── fonts/  images/
├── tools/                  ← publish_content.py وأدوات توليد الأصول
├── scripts/                ← بناء APK والتحقق منه
├── tests/
├── docs/
└── src/
    ├── core/               ← الإصدار والسمات
    ├── data/               ← المدن وقائمة الوصول السريع
    ├── domain/             ← المحتوى ومزامنته، المفضلة، الصلاة، التخزين
    ├── presentation/       ← controls/ و views/
    └── updater/            ← فحص التحديثات والتحديث الإلزامي
```

## الاختبارات

```bash
uv run --with pytest python -m pytest tests
```

اختبارات `test_hetzner_links.py` تتصل بالخادم وتفشل ما لم تكن الملفات منشورة.

## المحتوى والإصدارات

قبل أي نشر اقرأ [docs/RELEASE_AND_CONTENT_RULES.md](docs/RELEASE_AND_CONTENT_RULES.md).

---

## الخط

يستخدم التطبيق خط **Amiri** (أميري) من Google Fonts لعرض النصوص العربية.
يشكّل Flutter (محرك عرض Flet) الحروف العربية ويرتبها باتجاه RTL تلقائياً، بخلاف
Kivy الذي كان يتطلب `arabic-reshaper` + `python-bidi` يدوياً.

---

## ملاحظات تقنية

- **أوقات الصلاة** — تُحسب دون إنترنت بمكتبة `adhanpy` بحسب المدينة المختارة
  أو أقرب مدينة للموقع (انظر `docs/PRAYER_LOCATION.md`)، والافتراضية غزة.
- **الفضليات وإحصائيات المسبحة** — تُحفظ في ملفات JSON تحت مجلد بيانات
  المستخدم (`FLET_APP_STORAGE_DATA` عند التغليف، أو `~/.azkar_app` أثناء
  التطوير) عبر `domain/_storage.py`.
- **arabic-reshaper / python-bidi** — لم تعد مطلوبتين لتشغيل التطبيق؛ ما
  زالتا ضمن تبعيات التطوير فقط لاستخدامهما في `tools/relabel_buttons.py`.
