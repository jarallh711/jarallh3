# SolHelper / SolitaireBot 0.8.11 — حزمة مصدر قابلة للرفع إلى GitHub

هذه الحزمة تجمع شيئين:

1. **مرشح تعديلات Smali** على تطبيق SolitaireBot الأصلي (`patches/`, `scripts/`).
2. **أدوات SolHelper المستقلة**: قارئ لقطات الشاشة (`vision/`) ومحرك حالة Klondike وباحث عن الحل (`solver/`) وهيكل تطبيق Android (`android/`، لم يُبنَ بعد).

لا تحتوي الحزمة على APK الأصلي ولا مفاتيح توقيع ولا النسخة المستعادة الكاملة من Smali، لتجنب نشر ملف تطبيق طرف ثالث أو شيفرته دون التأكد من حقوق إعادة التوزيع.

## محتويات المستودع

```text
patches/             أجسام الدوال المعدلة (Smali) وخطة دمجها (plan.json)
scripts/             apply_source_patch.py وbuild.sh وemulator_smoke.sh وأدوات القوالب والأيقونة
vision/              board_detector.py وboard_reader.py وcard_recognizer.py وglyphs.py وtemplates.npz
solver/              game_state.py وbridge.py وsearch.py وexecutor_support.py وandroid_api.py وsolve_screenshot.py
android/             مشروع Gradle + Kotlin (غير مبني وغير مختبر) والأيقونات
docs/                لقطات الشاشة المرجعية (reference-screenshots) والتسميات اليدوية (labels) وsample-state.json
tests/               31 اختبار Python
input/SHA256SUMS     بصمة APK الأصلي المطلوب (الملف نفسه غير مرفوع)
.github/workflows/   اختبارات Python تلقائية على GitHub Actions
```

## ما الذي تغير في مرشح Smali 0.8.11؟

- `CardVision`: يسمح بمحاولة قراءة الشريط المكشوف ابتداءً من 18% وفق المسار المعدل، مع معالجة الإزاحة ورفض الشرائط القصيرة جدًا.
- `GlyphTemplates`: يمرر ارتفاع الجزء المكشوف إلى مسار التعرف الجديد.
- `BundledCardRecognizer`: يحاول قراءة الرقم والرمز من الزاوية العليا ضمن حدود الجزء المكشوف، ويرفض النتيجة الملتبسة.
- `RoundDiagnostics`: يحتفظ بآخر تقرير جولة متعدد الأحداث في ذاكرة العملية قبل مسح بيانات الجولة.

لم تتغير قواعد اللعبة أو مولد الحركات أو منفذ الحركات في التطبيق الأصلي، ولم تتم إضافة صلاحيات تحكم جديدة.

## أدوات SolHelper (Python)

المسار: لقطة شاشة ← حالة Klondike ← بحث عن تسلسل حركات.

- **القارئ** (`vision/board_reader.py`, `glyphs.py`): يحدد الأعمدة السبعة والمخزون والهدر والأساسات، ويقرأ الرتبة (A..K) والنوع (♠♥♦♣) بالقوالب. المجهول يبقى مجهولًا، والقراءة الملتبسة تُوسم «تحتاج مراجعة».
- **محرك الحالة** (`solver/game_state.py`): يتحقق من صحة التوزيع ويولّد الحركات القانونية. الأعمدة مرتبة من الأسفل إلى الأعلى، والأوراق المقلوبة تُمثَّل صراحةً بـ `face_up: false`.
- **الجسر** (`solver/bridge.py`): يحوّل قراءة الشاشة إلى حالة جزئية مع فحوص اتساق.
- **الباحث** (`solver/search.py`): بحث عن الفوز مع جدول حالات مكررة وأولوية للكشف.
- **الدعم للتنفيذ** (`executor_support.py`, `android_api.py`): إحداثيات النقر والتحقق بعد كل حركة.

### التشغيل

```bash
python -m pip install -r requirements-vision.txt
sudo apt-get install tesseract-ocr                     # اختياري: لقراءة الرتبة بـ OCR في card_recognizer
python solver/solve_screenshot.py docs/reference-screenshots/screen-05.jpg --allow-review
python solver/solve_screenshot.py shot.jpg --corrections fixes.json
python solver/search.py docs/sample-state.json          # حالة معروفة بالكامل ← حل كامل
python vision/board_detector.py docs/reference-screenshots/screen-01.jpg --output out-board.json
python vision/card_recognizer.py docs/reference-screenshots/screen-01.jpg --output out/cards.json
python -m unittest discover -s tests -v
python scripts/build_glyph_templates.py                 # إعادة بناء vision/templates.npz من docs/labels
python scripts/make_icon.py                             # يحتاج Pillow (requirements-dev.txt)
```

`board_detector.py` و`card_recognizer.py` نموذجان تجريبيان أقدم: الأول يكتشف مناطق وجوه البطاقات فقط، والثاني يقرأ الرتبة بـ OCR ويكتفي بالعائلة اللونية (أحمر/أسود) وكل مرشحاته «تحتاج مراجعة». القارئ الأساسي هو `board_reader.py`.

## ما تم قياسه فعلًا

- **31 اختبارًا ناجحًا** (`python -m unittest discover -s tests`)، وتشمل هندسة القص والتكامل النصي لتعديلات Smali وقارئ الشاشة ومحرك الحالة والباحث.
- **القارئ:** 7/7 على لقطة لم تُستخدم في التدريب، و32/33 على لقطة قريبة (والخطأ يُوسم «يحتاج مراجعة»).
- **الباحث:** على صفقات عشوائية معروفة بالكامل، نحو 73% خلال 10 آلاف عقدة، وكل حل يُعاد تشغيله على المحرك الأصلي.
- لقطات الشرح المعتمة تُرفض عمدًا.

## ما لم يُختبر (حدود معروفة)

- **شيفرة Kotlin لم تُبنَ ولم تُشغَّل.** `android/` هيكل Gradle يحتاج مراجعة، ولا يوجد Gradle wrapper (أنشئه بـ `gradle wrapper --gradle-version 8.7` أو دع Android Studio ينشئه). نقاط غير مؤكدة: توفر عجلات Chaquopy لـ numpy/opencv، وتحميل `templates.npz` من مصادر Python المعبأة.
- **لم يُبنَ APK ولم يُجتز اختبار محاكي** لمرشح Smali. اختبارات Python لا تنفذ Bytecode على Android.
- **لا حل مضمون مع الأوراق المقلوبة:** الخطة تصل إلى أول كشف ثم تُعاد بعد لقطة جديدة.
- **القوالب مبنية من لقطة واحدة:** ثبّت دقتها على لقطات أكثر قبل الاعتماد عليها. لقطات `docs/reference-screenshots/` أمثلة مرجعية وليست مجموعة اختبار واسعة.
- ترتيب سحب المخزون يجب معايرته مع سلوك اللعبة المستهدفة (سحب 1 أو 3 وإعادة التدوير).
- **النقر الآلي** لا يحدث إلا بعد موافقتك على كل حركة، ويتوقف عند أي فشل في التحقق. تحقق من شروط اللعبة التي تلعبها قبل استخدامه. لا توصل الأدوات التجريبية بالنقر التلقائي قبل قياس الدقة على مجموعة موسومة يدويًا.

## متطلبات بناء مرشح Smali محليًا

- JDK 17
- Apktool 2.11.1
- Android SDK Build-tools 35.0.0
- APK أصلي تملك حق استخدامه وتعديله، يطابق البصمة التالية تمامًا:

```text
25ed5171cf42ed277ba766291f93d484bcf0c01cbab7f225021f1700a1dbcfb2  original.apk
```

ضع الملف باسم `input/original.apk` (لن يرفعه Git بسبب `.gitignore`) ثم شغّل:

```bash
bash scripts/build.sh /path/to/apktool_2.11.1.jar
```

يتحقق السكربت من SHA-256 قبل فك التطبيق ودمج التعديلات، ويتوقف عمدًا إذا لم تتطابق البصمة. لا تغيّر ملف البصمة لتجاوز الفحص؛ استخدم الإصدار المطابق أو راجع التعديلات معه أولًا.

الناتج المتوقع: `out/SolitaireBot_0.8.11_Integrated_Candidate.apk`

يُوقَّع المرشح بمفتاح اختبار محلي وليس بمفتاح المطور الأصلي، فلا يصلح كتحديث فوق التطبيق الأصلي المثبت. اختبره على محاكي أو جهاز اختبار منفصل فقط.

## رفع المشروع إلى GitHub

من الهاتف:

1. فك ضغط الملف المنزَّل.
2. أنشئ مستودعًا جديدًا (يفضّل **Private**).
3. ارفع **محتويات** المجلد المستخرج وليس ملف ZIP.
4. تأكد من ظهور `.gitignore` و`.github/` و`README_AR.md` و`patches/` و`scripts/` و`tests/` في جذر المستودع (الملفات المخفية قد تُفقد عند الرفع من الهاتف).
5. افتح تبويب **Actions** وانتظر نجاح **SolHelper source checks**.

من الكمبيوتر أو Termux:

```bash
git init
git add .
git commit -m "Prepare SolHelper 0.8.11 source candidate"
git branch -M main
git remote add origin https://github.com/USERNAME/REPOSITORY.git
git push -u origin main
```

استبدل `USERNAME/REPOSITORY` بعنوان مستودعك. لا ترفع `original.apk` أو مفاتيح التوقيع أو بيانات الحسابات. إذا لم تكن متأكدًا من حقوق نشر التعديلات أو الصور فأبقِ المستودع Private.
