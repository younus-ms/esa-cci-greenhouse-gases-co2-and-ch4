# دليل الكود — CODE GUIDE

## بالعربية

### نظرة عامة
- `index.html` ملف واحد مكتفٍ بذاته: CSS ثم بيانات مدمجة (`PAYLOAD`، `REGIONS`، `ANALYSES`، `SRC`) ثم `STR` للنصوص ثم `app_core.js` ثم `app_screens1.js` ثم `app_screens2.js`.
- `source.zip` يحتوي الملفات الخام، وسكربتات البناء، وبيانات التحليل، وسكربت التنزيل.

### `build/regions.py`
قائمة المناطق: كل منطقة `id` واسم عربي/إنجليزي وقائمة صناديق `[lat0, lat1, lon0, lon1]` محاذاة لحدود خلايا 5°. لا يحتوي أي حساب.

### `build/extract.py`
1. يقرأ ملفي NetCDF بـ scipy، ويحوّل 1e20 إلى `NaN`.
2. `cell_mask` و`series`: متوسط مرجّح بـ cos(خط العرض) على الخلايا الصالحة فقط؛ الشهر بلا خلية صالحة يصبح `NaN` ولا يُقدَّر.
3. `trend`: يطرح متوسط الشهر القمري ثم يصلّح خطًا بالمربعات الصغرى، ويعيد الميل والخطأ المعياري وR².
4. `seasonal`: متوسط كل شهر قمري، ثم السعة = الأعلى − الأدنى.
5. `annual`: متوسط الأشهر المتاحة في كل سنة.
6. يجمع كل ذلك في `data/facts.json`، ويبني الشبكات المشفّرة في `data/embedded.json`.

### `build/anat.py`
`Builder` يجمع بطاقات التحليلات، مع دوال عائلية (`annual_mean`, `trend`, `seasonal`, `gap`, `yoy`, `coverage`) تُنتج الحقول الستة بالعربية والإنجليزية من الأرقام المحسوبة. كل نص يستخدم الأرقام فعليًا، والصيغة تُعرض بالأرقام المعوّضة.

### `build/sec_*.py`
توزيع التحليلات على الأقسام: `sec_egypt` (مصر)، `sec_arab` (العربي والجوار)، `sec_global` (العالم والعلاقات)، `sec_world` (القارات والمدن)، `sec_quality` (جودة البيانات). كل ملف يستدعي الدوال العائلية أو `add` لنص مخصص.

### `build/make_app.py`
يقرأ القوالب والبيانات ويُنتج `dist/index.html`: يستبدل العناصر النائبة، يعيد ترتيب الأقسام وترقيمها، ويبني `SRC` (الملفات، MD5، الروابط، الترخيص، الإسناد، المنهج، المشاكل).

### `app_core.js`
- `b64ToU16`/`b64ToU8`: فك تشفير الشبكات؛ 65535 = غياب.
- فك الترميز: `value = (stored + offset) / scale` (CO2 بـ ppm، الميثان بـ ppb).
- `regionSeries`: متوسط شهري مرجّح للمنطقة، مع تخزين مؤقت.
- `annual`, `climatology`, `trend`, `smooth12`: الحسابات الزمنية.
- الرسوم: `lineChart`, `barChart`, `heatmap`, `gridMap` — كلها SVG مبنية عناصرها يدويًا، مع مقاييس ألوان ومحاور.

### `app_screens1.js`
شاشات النظرة العامة والسلاسل والمقارنة: بناء عناصر التحكم (قوائم، مربعات اختيار، شريط أشهر) وربطها بإعادة الرسم، مع `expl()` لكل مخطط وجدول و`ctl()` لكل عنصر تحكم.

### `app_screens2.js`
شاشات المحاكاة والتحليلات والمصادر، ثم `applyLang`/`showScreen`/`init`. كل محاكاة تعيد الرسم عند تغيير مدخلاتها وتطبع الصيغة والوسم (مقيس/متوقع) والحساب العكسي.

### `verify/`
- `recompute.py`: يعيد حساب 68 رقمًا من الملفات الخام بكود مستقل.
- `extract.js`: يفتح الصفحة في Chrome بلا واجهة ويقرأ ما طُبع فعليًا (144 بطاقة + المؤشرات).
- `compare.py`: لكل بطاقة تحليل يعيد حساب رقمها من الملفات الخام ويقارنه بالمطبوع — 97 فحصًا.
- `selftest.js`: ينقر كل شاشة وعنصر تحكم وبطاقة باللغتين ويجمع أخطاء JavaScript.
- `shots.js`: لقطات كل شاشة باللغتين.

### `fetch.sh`
يعيد تنزيل الملفات الخام من نفس الروابط ويقارن بصمات MD5.

---

## In English

### Layout
- `index.html` is self-contained: CSS, then embedded data (`PAYLOAD`, `REGIONS`, `ANALYSES`, `SRC`), then `STR` strings, then `app_core.js`, `app_screens1.js`, `app_screens2.js`.
- `source.zip` holds the raw files, the build scripts, the analysis data and the fetch script.

### `build/regions.py`
The region list: each entry has an `id`, Arabic/English names and boxes `[lat0, lat1, lon0, lon1]` snapped to 5° cell edges. No computation lives here.

### `build/extract.py`
1. Reads both NetCDF files with scipy and turns 1e20 into `NaN`.
2. `cell_mask` and `series`: cosine-latitude weighted mean over valid cells only; a month with no valid cell becomes `NaN` and is never estimated.
3. `trend`: removes the mean calendar-month cycle, then least squares; returns slope, standard error and R².
4. `seasonal`: each calendar month averaged; amplitude = highest − lowest.
5. `annual`: mean of the months available in each year.
6. Writes `data/facts.json` and the encoded grids in `data/embedded.json`.

### `build/anat.py`
`Builder` collects the analysis cards, with family functions (`annual_mean`, `trend`, `seasonal`, `gap`, `yoy`, `coverage`) producing the six bilingual fields from computed numbers. Every sentence uses the numbers, and the formula is shown with them substituted.

### `build/sec_*.py`
Section assignment: `sec_egypt`, `sec_arab`, `sec_global` (globe and relationships), `sec_world` (continents and cities), `sec_quality` (data quality). Each calls the family functions or `add` for custom text.

### `build/make_app.py`
Assembles `dist/index.html`: replaces placeholders, reorders and renumbers sections, and builds `SRC` (files, MD5, URLs, licence, citations, method, problems).

### `app_core.js`
- `b64ToU16`/`b64ToU8` decode the grids; 65535 means missing.
- Decoding: `value = (stored + offset) / scale` (ppm for CO2, ppb for methane).
- `regionSeries` computes a cached weighted monthly mean per region.
- `annual`, `climatology`, `trend`, `smooth12` do the time computations.
- Charts: `lineChart`, `barChart`, `heatmap`, `gridMap`, all hand-built SVG with colour scales and axes.

### `app_screens1.js`
Overview, series and comparison screens: builds controls (selects, checkboxes, month slider) and re-renders on change, with `expl()` on every chart and table and `ctl()` on every control.

### `app_screens2.js`
Simulation, analyses and sources screens, then `applyLang`/`showScreen`/`init`. Each simulation re-renders on input change and prints its formula, its measured/projected tag and the reverse calculation.

### `verify/`
- `recompute.py`: recomputes 68 figures from the raw files with independent code.
- `extract.js`: opens the page in headless Chrome and reads what was actually printed (144 cards plus the KPIs).
- `compare.py`: for each analysis card, recomputes its figure from the raw files and compares it with the printed one — 97 checks.
- `selftest.js`: clicks every screen, control and card in both languages and collects JavaScript errors.
- `shots.js`: screenshots of every screen in both languages.

### `fetch.sh`
Re-downloads the raw files from the same URLs and compares MD5 hashes.
