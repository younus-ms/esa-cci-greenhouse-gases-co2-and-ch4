"""Helpers and analysis families shared by the section modules."""
import math

MN_EN = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October", "November", "December"]
MN_AR = ["يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو", "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر"]
GAS_AR = {"xco2": "ثاني أكسيد الكربون (XCO2)", "xch4": "الميثان (XCH4)"}
GAS_EN = {"xco2": "carbon dioxide (XCO2)", "xch4": "methane (XCH4)"}
UNIT = {"xco2": "ppm", "xch4": "ppb"}
UNIT_AR = {"xco2": "جزء في المليون", "xch4": "جزء في البليون"}
CONC_AR = {"xco2": "تركيز ثاني أكسيد الكربون", "xch4": "تركيز الميثان"}


def n(x, d=2):
    if x is None:
        return "—"
    s = f"{x:,.{d}f}"
    return s


def sg(x, d=2):
    if x is None:
        return "—"
    return f"{x:+,.{d}f}"


GLOB = {}
QUAL = {}
REL = {}
MONTHS = []


def mode_word(diff):
    return "يتجاوز" if diff > 0.05 else ("يقل عن" if diff < -0.05 else "يقارب")


class Builder:
    def __init__(self):
        self.items = []
        self.sec = None

    def section(self, sid, ar, en):
        self.sec = (sid, ar, en)

    def add(self, title_ar, title_en, fig_ar, fig_en, f_ar, f_en, a_ar, a_en, c_ar, c_en, e_ar, e_en):
        self.items.append(dict(n=len(self.items) + 1, sec=self.sec[0], sec_ar=self.sec[1], sec_en=self.sec[2],
                               title_ar=title_ar, title_en=title_en, fig_ar=fig_ar, fig_en=fig_en,
                               f_ar=f_ar, f_en=f_en, a_ar=a_ar, a_en=a_en, c_ar=c_ar, c_en=c_en,
                               e_ar=e_ar, e_en=e_en))

    # ---------------- generic families ----------------
    def annual_mean(self, rid, r, gas, year, extra_ar="", extra_en=""):
        g = r[gas]
        a = g["annual"].get(str(year))
        if not a:
            return
        place_ar, place_en = r["ar"], r["en"]
        val, nmon = a["mean"], a["months"]
        cells = g["annual_cells"][str(year)]
        unit, uar = UNIT[gas], UNIT_AR[gas]
        ga = GLOB[gas]["annual"].get(str(year))
        gap = val - ga["mean"] if ga else None
        pct = 100 * gap / ga["mean"] if ga else None
        se = QUAL[gas]["stderr_median"]
        rel = ("أعلى من المتوسط العالمي" if gap and gap > 0 else "أقل من المتوسط العالمي")
        rel_en = ("above" if gap and gap > 0 else "below")
        self.add(
            f"متوسط {GAS_AR[gas]} السنوي فوق {place_ar}، {year}",
            f"Annual mean {GAS_EN[gas]} over {place_en}, {year}",
            f"المؤشر: متوسط سنوي لـ{GAS_AR[gas]} في العمود الهوائي · المكان: {place_ar} ({r['cells']} خلية 5°×5°) · السنة: {year} · القيمة: {n(val)} {unit} من {nmon} شهراً و{cells:,} خلية-شهر صالحة.",
            f"Indicator: annual mean column {GAS_EN[gas]} · Place: {place_en} ({r['cells']} grid cells of 5°×5°) · Year: {year} · Value: {n(val)} {unit} from {nmon} monthly means and {cells:,} valid cell-months.",
            f"μ = Σ(xᵢ·cos φᵢ)/Σ(cos φᵢ) على الخلايا الصالحة = {n(val)} {unit}؛ عدد الأشهر المتاحة {nmon} من 12، وعدد الخلايا الصالحة في السنة {cells:,}.",
            f"μ = Σ(xᵢ·cos φᵢ)/Σ(cos φᵢ) over valid cells = {n(val)} {unit}; {nmon} of 12 months have data, {cells:,} valid cell-months in the year.",
            "كل خلية 5°×5° تُمثّل نحو 550 كم مربعاً، فالمربع يقارب حدود المنطقة ولا يطابقها؛ الأشهر الخالية من أي قياس صالح تُستبعد ولا تُقدَّر بقيمة.",
            "A 5°×5° cell stands for about 550 km, so the box approximates the area rather than tracing its border; months with no valid retrieval are dropped, never filled.",
            f"بلغ متوسط {year} في {place_ar} {n(val)} {unit}، أي {sg(gap)} {unit} ({sg(pct)}%) عن المتوسط العالمي لنفس السنة ({n(ga['mean']) if ga else '—'} {unit})، وهو {rel}؛ الفارق مقارنة بالخطأ المعياري الوسيط للاسترجاع ({n(se)} {unit}) {'أكبر' if gap and abs(gap) > se else 'ليس أكبر'} من ضجيج القياس.{extra_ar}",
            f"The {year} mean over {place_en} was {n(val)} {unit}, {sg(gap)} {unit} ({sg(pct)}%) {rel_en} the global mean for the same year ({n(ga['mean']) if ga else '—'} {unit}); that gap is {'larger' if gap and abs(gap) > se else 'not larger'} than the median retrieval standard error ({n(se)} {unit}).{extra_en}",
            f"يقيس هذا الرقم كثافة ثاني أكسيد الكربون أو الميثان في عمود الهواء فوق {place_ar} خلال سنة كاملة. التشبيه: كأنك تزن متوسط دخان غرفة كاملة لا نقطة واحدة أمام المدخنة. الأرقام مأخوذة من ملف ESA CCI الشبكي الشهري (5°×5°) بعد ترجيح كل خلية بمساحتها الحقيقية، ويهم لأن الفارق عن المتوسط العالمي هو ما يربط المكان بمصادره المحلية.",
            f"This figure measures how much CO2 or methane sits in the whole air column above {place_en} across one year. Think of it as the average smoke in a whole room rather than at one point near the chimney. The numbers come from the ESA CCI monthly 5°×5° grid, each cell weighted by its true area, and it matters because the gap against the global mean is what ties a place to its local sources.")

    def trend(self, rid, r, gas):
        g = r[gas]
        t = g["trend"]
        if not t:
            return
        unit, uar = UNIT[gas], UNIT_AR[gas]
        gslope = GLOB[gas]["trend"]["slope_yr"]
        diff = t["slope_yr"] - gslope
        yrs = 11.0
        total = t["slope_yr"] * yrs
        self.add(
            f"الاتجاه الخطي لـ{GAS_AR[gas]} فوق {r['ar']}، 2003–2014",
            f"Linear trend in {GAS_EN[gas]} over {r['en']}, 2003–2014",
            f"المؤشر: اتجاه خطي بعد إزالة الدورة الموسمية · المكان: {r['ar']} · الفترة: 2003-01 إلى 2014-12 ({t['n']} شهراً) · القيمة: {sg(t['slope_yr'])} {unit}/سنة (R²={n(t['r2'],3)}، الخطأ المعياري {n(t['se'],3)}).",
            f"Indicator: deseasonalised linear trend · Place: {r['en']} · Period: 2003-01 to 2014-12 ({t['n']} monthly means) · Value: {sg(t['slope_yr'])} {unit}/year (R²={n(t['r2'],3)}, standard error {n(t['se'],3)}).",
            f"β = Σ(tᵢ−t̄)(aᵢ−ā) / Σ(tᵢ−t̄)² = {sg(t['slope_yr'])} {unit}/سنة، حيث aᵢ = xᵢ − متوسط الشهر المقابل، t̄ = 2008.96، وعدد النقاط {t['n']}.",
            f"β = Σ(tᵢ−t̄)(aᵢ−ā) / Σ(tᵢ−t̄)² = {sg(t['slope_yr'])} {unit}/year, where aᵢ = xᵢ − the mean of the same calendar month, t̄ = 2008.96, and n = {t['n']}.",
            "يفترض خطاً مستقيماً بعد طرح متوسط الدورة الموسمية؛ لا يفصل بين نمو الغلاف الجوي وتغيّر الأجهزة أو تغطية القياس، فالرقم وصف للبيانات لا تفسير سببي.",
            "Assumes a straight line after removing the mean seasonal cycle; it does not separate atmospheric growth from instrument or sampling changes, so it describes the data rather than explaining causes.",
            f"بهذا المعدل يزيد {uar} فوق {r['ar']} بنحو {n(total)} {unit} على مدى 11 سنة، و{mode_word(diff)} المتوسط العالمي ({sg(gslope)} {unit}/سنة) بفارق {sg(diff)} {unit}/سنة؛ R²={n(t['r2'],3)} يعني أن الخط المستقيم يفسّر معظم التباين بعد إزالة الموسمية.",
            f"At this rate the column above {r['en']} gained about {n(total)} {unit} over 11 years, {'faster' if diff > 0.05 else ('slower' if diff < -0.05 else 'about as fast as')} the global mean ({sg(gslope)} {unit}/year), a difference of {sg(diff)} {unit}/year; R²={n(t['r2'],3)} means the straight line explains most of the variance left after removing seasonality.",
            f"يقيس هذا الرقم سرعة تراكم الغاز فوق {r['ar']} بعد استبعاد الصعود والهبوط الموسمي المتكرر. التشبيه: كأنك تقيس سرعة امتلاء خزان مع إلغاء التموّج اليومي. الأرقام من المتوسطات الشهرية للمربع نفسه، ويهم لأن المعدل السنوي هو ما يُقارن به أهداف خفض الانبعاثات.",
            f"This measures how fast the gas builds up above {r['en']} once the repeating seasonal swing is set aside. Think of the fill rate of a tank with the daily sloshing averaged out. The numbers come from the monthly means of the same box, and it matters because an annual rate is what emission targets are compared against.")

    def seasonal(self, rid, r, gas):
        g = r[gas]
        s = g["seasonal"]
        if not s or s["amp"] is None:
            return
        unit, uar = UNIT[gas], UNIT_AR[gas]
        share = 100 * s["amp"] / (g["annual"].get("2014", {}).get("mean") or s["peak_value"])
        self.add(
            f"الدورة الموسمية لـ{GAS_AR[gas]} فوق {r['ar']}",
            f"Seasonal cycle of {GAS_EN[gas]} over {r['en']}",
            f"المؤشر: سعة الدورة الموسمية (أعلى متوسط شهري ناقص أدنى متوسط شهري) · المكان: {r['ar']} · الفترة: 2003–2014 · القيمة: {n(s['amp'])} {unit}، القمة في {MN_AR[s['peak_month']-1]} ({n(s['peak_value'])} {unit}) والقاع في {MN_AR[s['trough_month']-1]} ({n(s['trough_value'])} {unit}).",
            f"Indicator: seasonal amplitude (highest monthly climatology minus lowest) · Place: {r['en']} · Period: 2003–2014 · Value: {n(s['amp'])} {unit}, peaking in {MN_EN[s['peak_month']-1]} ({n(s['peak_value'])} {unit}) and lowest in {MN_EN[s['trough_month']-1]} ({n(s['trough_value'])} {unit}).",
            f"A = max(clim) − min(clim) = {n(s['peak_value'])} − {n(s['trough_value'])} = {n(s['amp'])} {unit}؛ clim(m) = متوسط كل القيم الواقعة في الشهر m عبر 12 سنة ({s['months_used']} شهراً متاحاً).",
            f"A = max(clim) − min(clim) = {n(s['peak_value'])} − {n(s['trough_value'])} = {n(s['amp'])} {unit}; clim(m) = the mean of every value falling in calendar month m across the 12 years ({s['months_used']} months available).",
            "تفترض أن الدورة الموسمية ثابتة الطور والسعة على مدى 12 سنة، وأن الأشهر الناقصة لا تنحاز إلى فصل معيّن؛ وهي كذلك لا تفصل بين دورة النباتات والرياح من ناحية ودورة الانبعاثات من ناحية أخرى.",
            "Assumes the seasonal cycle keeps a stable phase and amplitude over 12 years and that missing months are not clustered in one season; it also does not separate the vegetation and transport cycle from the emission cycle.",
            f"يتغيّر {uar} فوق {r['ar']} بين {MN_AR[s['peak_month']-1]} و{MN_AR[s['trough_month']-1]} بمقدار {n(s['amp'])} {unit}، أي {n(share,1)}% من المستوى السنوي؛ وهذا يعني أن أي مقارنة بين شهرين مختلفين يجب أن تُقارن بنفس الشهر من سنة أخرى.",
            f"Column {GAS_EN[gas]} over {r['en']} swings by {n(s['amp'])} {unit} between {MN_EN[s['peak_month']-1]} and {MN_EN[s['trough_month']-1]}, which is {n(share,1)}% of the annual level; so comparing two different months without matching the calendar month would confuse the season with the trend.",
            f"يقيس هذا الرقم مقدار التذبذب الموسمي المتكرر. التشبيه: كأنك تقارن مستوى بحيرة في الصيف والشتاء فتجد فرقاً ثابتاً يتكرر كل سنة. الأرقام من متوسط كل شهر عبر السنوات، ويهم لأن الموسمية تخفي الاتجاه إن لم تُزل قبل حساب أي تغيّر سنوي.",
            f"This measures the size of the repeating yearly swing. Think of a lake that is always higher in summer than in winter. The numbers average each calendar month across the years, and it matters because seasonality masks the trend unless it is removed first.")

    def gap(self, rid, r, gas, year=None):
        g = r[gas]
        if not g.get("gap"):
            return
        year = g.get("gap_year")
        unit = UNIT[gas]
        se = QUAL[gas]["stderr_median"]
        ga = GLOB[gas]["annual"][str(year)]["mean"]
        val = g["annual"][str(year)]["mean"]
        self.add(
            f"فجوة {r['ar']} مقابل المتوسط العالمي في {GAS_AR[gas]}، {year}",
            f"Gap between {r['en']} and the global mean in {GAS_EN[gas]}, {year}",
            f"المؤشر: فرق المتوسط السنوي عن المتوسط العالمي · المكان: {r['ar']} · السنة: {year} · القيمة: {sg(g['gap'])} {unit} (المنطقة {n(val)} مقابل العالم {n(ga)}).",
            f"Indicator: regional annual mean minus the global annual mean · Place: {r['en']} · Year: {year} · Value: {sg(g['gap'])} {unit} (region {n(val)} versus globe {n(ga)}).",
            f"G = μ(المنطقة, {year}) − μ(العالم, {year}) = {n(val)} − {n(ga)} = {sg(g['gap'])} {unit}.",
            f"G = μ(region, {year}) − μ(globe, {year}) = {n(val)} − {n(ga)} = {sg(g['gap'])} {unit}.",
            "يفترض أن المتوسط العالمي والمنطقة محسوبان بالطريقة نفسها (ترجيح بالمساحة، نفس الخلايا) وأن الفارق يعبّر عن توزيع مكاني حقيقي لا عن اختلاف تغطية القياس بين المنطقتين.",
            "Assumes region and globe are averaged the same way (area weighting, same cells) and that the difference reflects real spatial structure rather than different sampling density between the two areas.",
            f"الفارق {sg(g['gap'])} {unit} {'أكبر' if abs(g['gap']) > se else 'أصغر'} من الخطأ المعياري الوسيط ({n(se)} {unit})، لذا {'يمكن' if abs(g['gap']) > se else 'لا يمكن'} قراءته كإشارة فوق ضجيج الاسترجاع؛ ومع ذلك هو صغير أمام تغيّر 11 سنة (نحو {n(abs(GLOB[gas]['trend']['slope_yr'])*11,1)} {unit}).",
            f"The gap of {sg(g['gap'])} {unit} is {'larger' if abs(g['gap']) > se else 'smaller'} than the median retrieval standard error ({n(se)} {unit}), so it {'can' if abs(g['gap']) > se else 'cannot'} be read as a signal above retrieval noise; either way it is small next to the 11-year change (about {n(abs(GLOB[gas]['trend']['slope_yr'])*11,1)} {unit}).",
            f"يقيس هذا الرقم هل الهواء فوق {r['ar']} أكثر أو أقل تشبّعاً من متوسط الكوكب. التشبيه: كأنك تقارن رطوبة بيت بمتوسط المدينة. الأرقام من متوسطات سنوية محسوبة بنفس الطريقة، ويهم لأن الفجوة الصغيرة تعني أن ما يُقاس فوق المكان يغلب عليه الهواء المخلوط عالمياً أكثر من الانبعاثات المحلية.",
            f"This asks whether the air above {r['en']} holds more or less gas than the planetary average. Think of comparing one house's humidity with the city average. Both numbers are annual means built the same way, and it matters because a small gap means the column above a place is dominated by well-mixed global air rather than by local emissions.")

    def yoy(self, rid, r, gas, year):
        g = r[gas]
        a = g["annual"]
        if str(year) not in a or str(year - 1) not in a:
            return
        d = a[str(year)]["mean"] - a[str(year - 1)]["mean"]
        pct = 100 * d / a[str(year - 1)]["mean"]
        unit = UNIT[gas]
        gd = GLOB[gas]["yoy"].get(str(year), {}).get("delta")
        self.add(
            f"التغيّر السنوي لـ{GAS_AR[gas]} فوق {r['ar']}، {year - 1}←{year}",
            f"Year-on-year change in {GAS_EN[gas]} over {r['en']}, {year - 1}→{year}",
            f"المؤشر: فرق المتوسط السنوي بين سنتين متتاليتين · المكان: {r['ar']} · السنة: {year} · القيمة: {sg(d)} {unit} ({sg(pct)}%).",
            f"Indicator: annual mean of one year minus the previous year · Place: {r['en']} · Year: {year} · Value: {sg(d)} {unit} ({sg(pct)}%).",
            f"Δ = μ({year}) − μ({year-1}) = {n(a[str(year)]['mean'])} − {n(a[str(year-1)]['mean'])} = {sg(d)} {unit}، والنسبة {sg(pct)}%.",
            f"Δ = μ({year}) − μ({year-1}) = {n(a[str(year)]['mean'])} − {n(a[str(year-1)]['mean'])} = {sg(d)} {unit}, i.e. {sg(pct)}%.",
            "المتوسطان محسوبان من أشهر متاحة قد تختلف بين السنتين، وتقلّبات التغطية بين سنة وأخرى تنتقل إلى الفرق؛ لذلك يُقرأ الفرق مع عدد الأشهر المتاحة في كل سنة.",
            "The two means use whichever months are available, which can differ between years, and sampling changes carry into the difference; the change is therefore read together with the month counts.",
            f"تغيّر المستوى فوق {r['ar']} بمقدار {sg(d)} {unit} في سنة واحدة، مقابل {sg(gd)} {unit} عالمياً في السنة نفسها؛ الفرق بينهما ({sg(d - gd) if gd is not None else '—'} {unit}) يعكس أساساً تقلّب النقل الجوي والتغطية لا انبعاثاً محلياً مفاجئاً.",
            f"The level above {r['en']} moved {sg(d)} {unit} in one year against {sg(gd)} {unit} globally in the same year; the difference between the two ({sg(d - gd) if gd is not None else '—'} {unit}) mainly reflects transport variability and sampling, not a sudden local emission.",
            f"يقيس هذا الرقم مقدار التغيّر من سنة لأخرى، وهو الرقم الذي يقرأه من يتابع الانبعاثات سنوياً. التشبيه: كأنك تقارن رصيد حساب في نهاية سنة ونهايتها السابقة. الأرقام من متوسطات سنوية، ويهم لأن سنة واحدة قد تعلو أو تهبط دون أن يتغيّر الاتجاه الطويل.",
            f"This is the step from one year to the next, the number people watch in annual emission reporting. Think of comparing a bank balance at two year-ends. The numbers are annual means, and it matters because a single year can jump up or down without the long trend changing.")

    def coverage(self, rid, r, gas):
        g = r[gas]
        unit = UNIT[gas]
        miss = 144 - g["months_with_data"]
        self.add(
            f"تغطية قياس {GAS_AR[gas]} فوق {r['ar']}",
            f"Measurement coverage of {GAS_EN[gas]} over {r['en']}",
            f"المؤشر: عدد الأشهر التي تحتوي قياساً صالحاً وعدد الخلايا الصالحة · المكان: {r['ar']} · الفترة: 2003–2014 · القيمة: {g['months_with_data']} شهراً من 144 ({n(100*g['months_with_data']/144,1)}%) و{g['valid_cells']:,} خلية-شهر صالحة من {144*r['cells']:,}.",
            f"Indicator: months with at least one valid retrieval and valid cell-months · Place: {r['en']} · Period: 2003–2014 · Value: {g['months_with_data']} of 144 months ({n(100*g['months_with_data']/144,1)}%) and {g['valid_cells']:,} valid cell-months out of {144*r['cells']:,}.",
            f"C = الأشهر المتاحة/144 = {g['months_with_data']}/144 = {n(100*g['months_with_data']/144,1)}%؛ وكثافة القياس = {g['valid_cells']:,}/{144*r['cells']:,} = {n(100*g['valid_cells']/(144*r['cells']),1)}%.",
            f"C = months with data / 144 = {g['months_with_data']}/144 = {n(100*g['months_with_data']/144,1)}%; sampling density = {g['valid_cells']:,}/{144*r['cells']:,} = {n(100*g['valid_cells']/(144*r['cells']),1)}%.",
            "الخلية تُعدّ صالحة إذا احتوت قياساً واحداً على الأقل في الشهر؛ لا يُستنتج من التغطية أن القياس ممثل إحصائياً لكل الخلية، ولا تُملأ الفجوات بأي تقدير.",
            "A cell counts as valid if it holds at least one retrieval that month; coverage does not imply the retrieval represents the whole cell statistically, and no gap is filled by estimation.",
            f"من أصل 144 شهراً تحتوي {r['ar']} على قياس في {g['months_with_data']} شهراً، وتغيب {miss} أشهر تماماً؛ لذلك أي رقم سنوي هنا يغطي ما قيس فعلاً، والمناطق ذات التغطية الأدنى تُقرأ بحذر أكبر.",
            f"Of 144 months, {r['en']} has a retrieval in {g['months_with_data']} and none at all in {miss}; so any annual figure here covers what was actually measured, and areas with thinner sampling deserve more caution.",
            f"يقيس هذا الرقم كم من الشبكة مملوء بالقياس فعلاً. التشبيه: كأنك تنظر إلى صورة فيها بكسلات سوداء. الأرقام من عدّ الخلايا الصالحة في الملف نفسه، ويهم لأن الفجوات ليست فراغاً في الغلاف الجوي بل فراغاً في الرصد.",
            f"This counts how much of the grid actually holds a retrieval. Think of a photograph with missing pixels. The counts come from the file itself, and it matters because the gaps are gaps in observation, not in the atmosphere.")
