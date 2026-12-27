"""Assemble dist/index.html from the parts, data and the raw-file manifest."""
import hashlib
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")
RAW = os.path.join(ROOT, "raw")
DIST = os.path.join(ROOT, "dist")
os.makedirs(DIST, exist_ok=True)

BASE = "https://data.ceda.ac.uk/neodc/esacci/ghg"
FILES = [
    ("xco2_ghgcci_l3_v100_200301_201412.nc", BASE + "/data/obs4mips/crdp_3/CO2/v100/xco2_ghgcci_l3_v100_200301_201412.nc"),
    ("xch4_ghgcci_l3_v100_200301_201412.nc", BASE + "/data/obs4mips/crdp_3/CH4/v100/xch4_ghgcci_l3_v100_200301_201412.nc"),
    ("00README_catalogue_and_licence.txt", BASE + "/data/obs4mips/crdp_3/CH4/v100/00README_catalogue_and_licence.txt"),
    ("00README_catalogue_and_licence.CO2-folder.txt", BASE + "/data/obs4mips/crdp_3/CO2/v100/00README_catalogue_and_licence.txt"),
    ("esacci_ghg_terms_and_conditions.txt", BASE + "/esacci_ghg_terms_and_conditions.txt"),
    ("00README", BASE + "/00README"),
]
manifest = []
for name, url in FILES:
    p = os.path.join(RAW, name)
    if not os.path.exists(p):
        continue
    h = hashlib.md5(open(p, "rb").read()).hexdigest()
    manifest.append(dict(name=name, size=os.path.getsize(p), md5=h, url=url))

licence = open(os.path.join(RAW, "esacci_ghg_terms_and_conditions.txt"), encoding="utf-8").read()

SRC = dict(
    files=manifest,
    licence=licence,
    licence_source="https://artefacts.ceda.ac.uk/licences/specific_licences/esacci_ghg_terms_and_conditions.pdf (text version: data.ceda.ac.uk/neodc/esacci/ghg/esacci_ghg_terms_and_conditions.txt)",
    citations=[
        "Reuter, M.; Buchwitz, M.; Aben, I.; Boesch, H.; Butz, A.; Detmers, R.G.; Hasekamp, O.P.; Heymann, J.; Parker, R.J.; Schneising, O.; Somkuti, P. (2016): ESA Greenhouse Gases Climate Change Initiative (GHG_cci): Merged SCIAMACHY and GOSAT Level 3 gridded atmospheric column-average carbon dioxide (XCO2) product in Obs4MIPs format. Centre for Environmental Data Analysis, 10 October 2016. doi:10.5285/3FAE8371-0CBB-4B21-9EA6-7A1FC293C4A2",
        "Buchwitz, M.; Reuter, M.; Aben, I.; Boesch, H.; Butz, A.; Detmers, R.G.; Frankenberg, C.; Hasekamp, O.P.; Parker, R.J.; Schneising, O.; Somakuti, P. (2016): ESA Greenhouse Gases Climate Change Initiative (GHG_cci): Merged SCIAMACHY and GOSAT Level 3 gridded atmospheric column-average methane (XCH4) product in Obs4MIPs format. Centre for Environmental Data Analysis, 10 October 2016. doi:10.5285/C965E4AC-D2AF-4BAA-9E99-A234E9BA0193",
    ],
    method_ar=[
        "المصدر ملفان شبكيان شهريان من ESA CCI GHG (CRDP3) بصيغة Obs4MIPs: XCO2 وXCH4، تغطيان 144 شهراً من 2003-01 إلى 2014-12 على شبكة 5°×5° (36 خط عرض × 72 خط طول).",
        "القيم مخزّنة في الملف ككسر جزيئي (وحدة «1»)؛ تُضرب في 10⁶ لثاني أكسيد الكربون (ppm) وفي 10⁹ للميثان (ppb). قيمة الحشو 1e20 تُعامل كغياب قياس ولا تُستبدل بأي تقدير.",
        "متوسط أي منطقة هو متوسط مرجّح بجيب عرض الخلية على الخلايا الصالحة فقط؛ الأشهر التي لا تحتوي خلية صالحة تُستبعد ولا تُملأ.",
        "الاتجاه الخطي يُحسب على الشذوذ بعد طرح متوسط الشهر القمري (إزالة الموسمية)، بطريقة المربعات الصغرى، ويُعرض مع R² والخطأ المعياري.",
        "الموسمية هي متوسط كل شهر قمري عبر 12 سنة؛ سعتها = أعلى متوسط شهري ناقص أدنى متوسط شهري.",
        "كل الأرقام في هذا الملف محسوبة مسبقاً من الملفات الخام نفسها ومدمجة داخله؛ التطبيق لا يتصل بالشبكة إطلاقاً، وكل ما يعرضه يمكن إعادة حسابه من البيانات المدمجة.",
    ],
    method_en=[
        "The source is two monthly gridded ESA CCI GHG files (CRDP3) in Obs4MIPs format: XCO2 and XCH4, covering 144 months from 2003-01 to 2014-12 on a 5°×5° grid (36 latitudes × 72 longitudes).",
        "Values are stored as mole fraction (unit '1'); CO2 is multiplied by 10⁶ (ppm) and methane by 10⁹ (ppb). The fill value 1e20 is treated as a missing retrieval and never replaced by an estimate.",
        "A regional mean is the cosine-of-latitude weighted mean over valid cells only; months with no valid cell are dropped, never filled.",
        "The linear trend is least squares on anomalies after removing the mean calendar-month cycle, reported with R² and standard error.",
        "Seasonality is each calendar month averaged across the 12 years; its amplitude is the highest monthly mean minus the lowest.",
        "Every figure in this file was computed ahead of time from the raw files and embedded here; the app makes no network call at all, and everything it shows can be recomputed from the embedded data.",
    ],
    problems=[
        dict(ar="سجل الكتالوج يقول إن المنتج «Superseded» (استُبدل بإصدار أحدث)، ومع ذلك بقي متاحاً للتحميل؛ استُخدمت النسخة المتاحة فعلاً ونُسبت إلى CRDP3 صراحةً.",
             en="The catalogue marks the product 'Superseded' while it stays downloadable; the version that actually downloads was used and is attributed to CRDP3 explicitly."),
        dict(ar="ملف README داخل مجلد ثاني أكسيد الكربون يصف الميثان (XCH4) ويحمل رابط سجل الميثان؛ اعتُمد اسم المتغير داخل ملف NetCDF (xco2) لا نص README.",
             en="The README inside the CO2 folder describes methane (XCH4) and links the methane catalogue record; the NetCDF variable name (xco2) was used, not the README."),
        dict(ar="README يطلب مراسلة مكتب المساعدة للوصول، بينما الكتالوج يصف البيانات كعامة، والتحميل نجح بلا تسجيل؛ سُجّل التعارض واستُخدم الوصول العام الفعلي.",
             en="The README asks users to contact the helpdesk for access while the catalogue calls the data public and the download succeeded unauthenticated; the conflict is recorded and the actual open access used."),
        dict(ar="التغطية غير متجانسة: 21.7% فقط من خلايا ثاني أكسيد الكربون و33.8% من خلايا الميثان تحمل قياساً، وبعض صفوف العرض القطبية خالية تماماً من قياس ثاني أكسيد الكربون.",
             en="Coverage is uneven: only 21.7% of CO2 cell-months and 33.8% of methane cell-months hold a retrieval, and some polar latitude rows have no CO2 retrieval at all."),
        dict(ar="نسبة الفترات إلى أجهزة (SCIAMACHY حتى 2012، GOSAT من 2009) استنتاج من عمر المهمات، وليست معلَنة داخل الملف الشبكي؛ اختبار القفزة عند حدود العصور معروض كتحليل مستقل.",
             en="Mapping periods to instruments (SCIAMACHY to 2012, GOSAT from 2009) is inferred from mission lifetimes, not declared inside the gridded file; the step test at era boundaries is shown as its own analysis."),
        dict(ar="المنتج ليس له بُعد قطري (بلد): كل تحليل «مصر» هو مربع إحداثيات 5°×5° يقارب حدود البلد ولا يطابقها، وخلايا المدن هي الخلية التي تحتوي مركز المدينة.",
             en="The product has no country dimension: every 'Egypt' analysis is a 5°×5° coordinate box that approximates the border, and a city cell is simply the cell containing the city centre."),
    ],
)

emb = json.load(open(os.path.join(DATA, "embedded.json")))
analyses = json.load(open(os.path.join(DATA, "analyses.json")))
from regions import REGIONS as REGDEF

# section order: Egypt, Arab, global, world, quality, relationships; renumber
ORDER = ["egy", "arab", "glob", "world", "qual", "rel"]
analyses.sort(key=lambda a: (ORDER.index(a["sec"]), a["n"]))
for i, a in enumerate(analyses, 1):
    a["n"] = i

regions_js = [dict(id=r["id"], ar=r["ar"], en=r["en"], boxes=r["boxes"], kind=r["kind"]) for r in REGDEF]

tpl = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
parts = {
    "__CSS__": open(os.path.join(HERE, "app.css"), encoding="utf-8").read(),
    "__PAYLOAD__": json.dumps(emb, separators=(",", ":")),
    "__REGIONS__": json.dumps(regions_js, ensure_ascii=False, separators=(",", ":")),
    "__ANALYSES__": json.dumps(analyses, ensure_ascii=False, separators=(",", ":")),
    "__SRC__": json.dumps(SRC, ensure_ascii=False, separators=(",", ":")),
    "__STRINGS__": open(os.path.join(HERE, "app_strings.js"), encoding="utf-8").read(),
    "__CORE__": open(os.path.join(HERE, "app_core.js"), encoding="utf-8").read(),
    "__SCREENS1__": open(os.path.join(HERE, "app_screens1.js"), encoding="utf-8").read(),
    "__SCREENS2__": open(os.path.join(HERE, "app_screens2.js"), encoding="utf-8").read(),
}
out = tpl
for k, v in parts.items():
    out = out.replace("/*" + k + "*/", v)
assert "/*__" not in out, "unreplaced placeholder"
path = os.path.join(DIST, "index.html")
open(path, "w", encoding="utf-8").write(out)
print("wrote", path, os.path.getsize(path), "bytes; analyses", len(analyses))
