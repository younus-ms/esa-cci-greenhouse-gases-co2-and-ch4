# غازات الدفيئة من الفضاء (ESA CCI) — تطبيق تحليل أوفلاين

![لقطة من البرنامج / Screenshot](shots/overview-ar.png)

**أسئلة يجيبها:** هل يرتفع التركيز فوق مصر أسرع من المتوسط؟ وأين تتركّز البؤر؟
**Questions it answers:** Do concentrations over Egypt rise faster than the global mean, and where are the hotspots?


## بالعربية

هذا التطبيق ملف HTML واحد يعمل بلا إنترنت، ويحلّل تركيز ثاني أكسيد الكربون (XCO2) والميثان (XCH4) في العمود الهوائي من منتج ESA CCI GHG (CRDP3، صيغة Obs4MIPs) المنشور على أرشيف CEDA.

**ما بداخله**

- خريطة شهرية للشبكة 5°×5° (36 خط عرض × 72 خط طول) لكل غاز، مع خريطة عدد الأرصاد.
- سلاسل زمنية شهرية وسنوية لأي منطقة من 87 منطقة (مصر، المنطقة العربية، الجوار، القارات، المحيطات، مدن).
- مقارنة منطقتين، وترتيب المناطق في سنة، وجدول إحصاءات.
- أربع محاكاكات: تمديد الاتجاه، نموذج موسمي، سيناريو نمو، تقارب فجوة إقليمية؛ كل واحدة تطبع صيغتها وتفرّق بين المقيس والمتوقع وتحسب العكس من هدف.
- 144 تحليلًا مرقّمًا في ستة أقسام: مصر (25)، المنطقة العربية والجوار (38)، العالم (24)، مناطق ومدن العالم (36)، جودة البيانات (14)، علاقات ومقارنات (7). كل تحليل: أرقامه (المؤشر والمكان والسنة)، صيغته بالأرقام، افتراضه، استنتاجه، وشرح مبسّط من أربعة أجزاء.
- شاشة مصادر ومنهج: الترخيص كما نُشر، الإسناد والـDOI، قائمة الملفات ببصمات MD5 وروابطها، والمنهج ومشاكل المصدر.
- عربي وإنجليزي مع لغة افتراضية محفوظة، واتجاه RTL كامل.

**الأرقام الأساسية** (محسوبة من البيانات المدمجة)

- المتوسط العالمي لثاني أكسيد الكربون: 374.58 جزء في المليون في 2003 ← 396.82 في 2014؛ الاتجاه +2.04 جزء في المليون سنويًا (R²=0.99).
- المتوسط العالمي للميثان: 1741.34 جزء في البليون في 2003 ← 1802.58 في 2014؛ الاتجاه +5.62 جزء في البليون سنويًا.
- مصر: اتجاه +2.14 جزء في المليون سنويًا لثاني أكسيد الكربون، وسعة موسمية 5.54 جزء في المليون (القمة مايو)، وفجوة +1.13 جزء في المليون فوق المتوسط العالمي في 2014.
- التغطية: 81,123 خلية-شهر صالحة لثاني أكسيد الكربون من 373,248 (21.7%)، و126,270 للميثان (33.8%).

**التحقق** (كما هو منفّذ في هذا المجلد)

- `verify/recompute.py` + `verify/extract.js` + `verify/compare.py`: 97 فحصًا مستقلًا يعيد حساب كل رقم من ملفات NetCDF الخام بكود لا يشارك التطبيق فيه، ويقارنه بما تطبعه الصفحة فعليًا في Chrome بلا واجهة. النتيجة: 97/97.
- `verify/selftest.js`: 1,430 نقرة تغطي كل شاشة وكل عنصر تحكم وكل تحليل باللغتين، بلا أي خطأ JavaScript، مع التأكد أن اللغة الافتراضية تُحفظ بعد إعادة التحميل.
- `shots/`: لقطات حقيقية لكل شاشة باللغتين (14 صورة) راجعها المؤلف بصريًا.

**التشغيل**: افتح `index.html` بأي متصفح حديث. لا يحتاج خادمًا ولا إنترنت.

**الحدود المعروفة**

- المنتج ليس له بُعد قطري: «مصر» هنا مربع إحداثيات 5°×5° يقارب الحدود ولا يطابقها، وخلية المدينة هي الخلية التي تحتوي مركزها.
- 144 شهرًا فقط (2003–2014)، والمنتج مصنّف «Superseded» في كتالوج CEDA.
- التغطية غير متجانسة، وبعض صفوف العرض القطبية خالية تمامًا من قياس ثاني أكسيد الكربون؛ لا تُملأ أي فجوة بتقدير.
- لا يُفصل بين نمو الغلاف الجوي وتغيّر الأجهزة إلا باختبار القفزة المعروض كتحليل مستقل.

---

## In English

A single offline HTML file that analyses column carbon dioxide (XCO2) and methane (XCH4) from the ESA CCI GHG product (CRDP3, Obs4MIPs format) published on the CEDA archive.

**Contents**

- Monthly maps of the 5°×5° grid (36 latitudes × 72 longitudes) for both gases, plus a sounding-count map.
- Monthly and annual series for any of 87 regions (Egypt, the Arab region, neighbours, continents, oceans, cities).
- Two-region comparison, a regional ranking for a chosen year, and a statistics table.
- Four simulations (trend extension, seasonal model, growth scenario, regional gap convergence); each prints its formula, tags measured versus projected, and inverts a target.
- 144 numbered analyses in six sections: Egypt (25), Arab region and neighbours (38), globe (24), world regions and cities (36), data quality (14), relationships (7). Each carries its figures (indicator, place, year), the formula with the real numbers substituted, its assumption, its conclusion, and a four-part plain explanation.
- Sources and method screen: the licence as published, citations and DOIs, the file list with MD5 and URLs, the method, and the source problems found.
- Arabic and English with a saved default language and full RTL.

**Headline numbers** (computed from the embedded data)

- Global CO2: 374.58 ppm in 2003 → 396.82 ppm in 2014; trend +2.04 ppm/year (R²=0.99).
- Global methane: 1741.34 ppb in 2003 → 1802.58 ppb in 2014; trend +5.62 ppb/year.
- Egypt: +2.14 ppm/year for CO2, seasonal amplitude 5.54 ppm (May peak), and +1.13 ppm above the global mean in 2014.
- Coverage: 81,123 valid CO2 cell-months of 373,248 (21.7%), and 126,270 for methane (33.8%).

**Verification** (as shipped in this folder)

- `verify/recompute.py` + `verify/extract.js` + `verify/compare.py`: 97 independent checks that recompute each figure from the raw NetCDF files with code the app does not share, and compare it with what the page actually prints in headless Chrome. Result: 97/97.
- `verify/selftest.js`: 1,430 clicks covering every screen, control and analysis in both languages, with zero JavaScript errors, and confirmation that the default language survives a reload.
- `shots/`: real screenshots of every screen in both languages (14 images), reviewed visually.

**Running it**: open `index.html` in any modern browser. No server, no network.

**Known limits**

- The product has no country dimension: "Egypt" here is a 5°×5° coordinate box that approximates the border, and a city cell is the cell containing the city centre.
- Only 144 months (2003–2014), and the product is marked "Superseded" in the CEDA catalogue.
- Coverage is uneven and some polar latitude rows have no CO2 retrieval at all; no gap is filled by estimation.
- Atmospheric growth is not separated from instrument changes except through the step test shown as its own analysis.

**Attribution**: Reuter et al. (2016), doi:10.5285/3FAE8371-0CBB-4B21-9EA6-7A1FC293C4A2 (XCO2) and Buchwitz et al. (2016), doi:10.5285/C965E4AC-D2AF-4BAA-9E99-A234E9BA0193 (XCH4), Centre for Environmental Data Analysis. Use is covered by the ESA CCI GHG terms and conditions reproduced in full inside the app.

## لينكس / Linux

```bash
bash run.sh
# ثم افتح http://localhost:8000/index.html في المتصفح
```

نفس الخطوات من شِل: السكربت يبدأ سيرفر محلي على المنفذ 8000 (غيّره بـ `PORT=9000 bash run.sh`).

```bash
bash run.sh
# then open http://localhost:8000/index.html in the browser
```

The same steps from a shell: the script starts a local server on port 8000 (change it with `PORT=9000 bash run.sh`).
