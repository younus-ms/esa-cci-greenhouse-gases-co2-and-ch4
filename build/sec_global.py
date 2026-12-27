from anat import Builder, GLOB, REGIONS, REL, QUAL, n, sg, MN_AR, MN_EN, GAS_AR, GAS_EN, UNIT, UNIT_AR


def build(b: Builder):
    b.section("glob", "العالم", "Whole globe")
    g = REGIONS["GLOBE"]
    for y in (2003, 2006, 2009, 2012, 2014):
        b.annual_mean("GLOBE", g, "xco2", y)
    b.trend("GLOBE", g, "xco2")
    b.trend("GLOBE", g, "xch4")
    b.seasonal("GLOBE", g, "xco2")
    b.seasonal("GLOBE", g, "xch4")
    for gas in ("xco2", "xch4"):
        mx = GLOB[gas]["max"]; mn = GLOB[gas]["min"]
        unit, uar = UNIT[gas], UNIT_AR[gas]
        ymax, mmax = mx["month"][:4], int(mx["month"][5:])
        ymin, mmin = mn["month"][:4], int(mn["month"][5:])
        b.add(
            f"أعلى متوسط شهري عالمي لـ{GAS_AR[gas]}",
            f"Highest monthly global mean of {GAS_EN[gas]}",
            f"المؤشر: أعلى متوسط شهري عالمي مرجّح بالمساحة · المكان: الكرة الأرضية · الشهر: {mx['month']} · القيمة: {n(mx['value'])} {unit}.",
            f"Indicator: highest area-weighted global monthly mean · Place: whole globe · Month: {mx['month']} · Value: {n(mx['value'])} {unit}.",
            f"argmax على 144 متوسطاً شهرياً = {n(mx['value'])} {unit} في {mx['month']}؛ ومتوسط سنة {ymax} كاملة {n(GLOB[gas]['annual'][ymax]['mean'])} {unit}.",
            f"argmax over 144 monthly means = {n(mx['value'])} {unit} in {mx['month']}; the full-year {ymax} mean is {n(GLOB[gas]['annual'][ymax]['mean'])} {unit}.",
            "المتوسط العالمي مرجّح بجيب عرض الخلية، ويشمل فقط الخلايا ذات القياس الصالح؛ الأشهر الأولى من السجل تعتمد على قياس أقل كثافة، وهو ما لا يغيّر القمة هنا لكنه يقيّد الدقة.",
            "The global mean is weighted by the cosine of latitude and uses only cells with a valid retrieval; the early record rests on thinner sampling, which does not move this peak but limits its precision.",
            f"القمة {n(mx['value'])} {unit} في {mx['month']} تقع في ذروة الدورة الموسمية الشمالية، وهي أعلى من أدنى قيمة مسجلة ({n(mn['value'])} {unit} في {mn['month']}) بمقدار {n(mx['value'] - mn['value'])} {unit}؛ جزء من هذا الفرق موسمي وجزء اتجاه صاعد.",
            f"The peak of {n(mx['value'])} {unit} in {mx['month']} sits at the northern seasonal maximum and is {n(mx['value'] - mn['value'])} {unit} above the lowest month on record ({n(mn['value'])} {unit} in {mn['month']}); part of that gap is seasonal, part is the rising trend.",
            f"يقيس هذا الرقم أعلى مستوى شهري بلغه الغاز في الغلاف الجوي كله. التشبيه: كأنك ترصد أعلى قراءة لميزان حرارة في مدينة على مدى 12 سنة. الأرقام من المتوسط الشهري العالمي في الملف، ويهم لأنه يحدد الحد الأعلى الذي وصلت إليه السلسلة فعلاً لا تقديراً.",
            f"This is the highest monthly level the gas reached in the whole atmosphere. Think of the hottest reading a city thermometer recorded over 12 years. The number is the global monthly mean in the file, and it matters because it marks the highest level the record actually reached, not an estimate.")
        b.add(
            f"أدنى متوسط شهري عالمي لـ{GAS_AR[gas]}",
            f"Lowest monthly global mean of {GAS_EN[gas]}",
            f"المؤشر: أدنى متوسط شهري عالمي · المكان: الكرة الأرضية · الشهر: {mn['month']} · القيمة: {n(mn['value'])} {unit}.",
            f"Indicator: lowest area-weighted global monthly mean · Place: whole globe · Month: {mn['month']} · Value: {n(mn['value'])} {unit}.",
            f"argmin على 144 متوسطاً شهرياً = {n(mn['value'])} {unit} في {mn['month']}؛ ومتوسط سنة {ymin} {n(GLOB[gas]['annual'][ymin]['mean'])} {unit}.",
            f"argmin over 144 monthly means = {n(mn['value'])} {unit} in {mn['month']}; the {ymin} annual mean is {n(GLOB[gas]['annual'][ymin]['mean'])} {unit}.",
            "الأدنى قد يقع في أول السنة الأولى لأن الغلاف الجوي كان أقل امتلاءً آنذاك، وليس لأن الشهر نفسه أبرد موسمياً؛ لذلك لا تُقارن هذه القيمة بشهر من سنة أخرى دون إزالة الاتجاه.",
            "The minimum can fall in the first year simply because the atmosphere held less gas then, not because that calendar month is seasonally low; it should not be compared with a month from another year without removing the trend.",
            f"أدنى قيمة ({n(mn['value'])} {unit}) تعود إلى {mn['month']}، أي بداية السجل، ما يؤكد أن الاتجاه الصاعد يغلب على الموسمية عند مقارنة الأشهر المتباعدة؛ الفرق عن القمة {n(mx['value'] - mn['value'])} {unit} يعادل نحو {n((mx['value'] - mn['value'])/abs(GLOB[gas]['trend']['slope_yr']),1)} سنة من الاتجاه الحالي.",
            f"The lowest value ({n(mn['value'])} {unit}) belongs to {mn['month']}, the start of the record, confirming that the rising trend dominates seasonality across distant months; the gap to the peak equals about {n((mx['value'] - mn['value'])/abs(GLOB[gas]['trend']['slope_yr']),1)} years of the current trend.",
            f"يقيس هذا الرقم أدنى مستوى شهري عالمي في السجل. التشبيه: كأنك تنظر إلى أول صورة في ألبوم وتقارنها بالأخيرة. الرقم من المتوسط العالمي الشهري، ويهم لأنه الأساس الذي تُقاس عليه كل الزيادة اللاحقة.",
            f"This is the lowest global monthly level on record. Think of the first photograph in an album compared with the last. It comes from the global monthly mean, and it matters because every later increase is measured from this base.")

    for y in (2004, 2008, 2009, 2010, 2011, 2013, 2014):
        b.yoy("GLOBE", g, "xco2", y)

    # instrument-era levels and residual step test
    for gas in ("xco2", "xch4"):
        e = GLOB[gas]["era"]; unit = UNIT[gas]
        uar = UNIT_AR[gas]
        b.add(
            f"مستوى {GAS_AR[gas]} في عصور الأجهزة الثلاثة",
            f"{GAS_EN[gas].capitalize()} level across the three instrument eras",
            f"المؤشر: متوسط عالمي لكل عصر قياس · المكان: الكرة الأرضية · الفترات: 2003–2008 (SCIAMACHY)، 2009–2011 (مشترك)، 2012–2014 (GOSAT) · القيم: {n(e['sci'])} / {n(e['mix'])} / {n(e['gosat'])} {unit}.",
            f"Indicator: global mean per instrument era · Place: whole globe · Periods: 2003–2008 (SCIAMACHY), 2009–2011 (overlap), 2012–2014 (GOSAT) · Values: {n(e['sci'])} / {n(e['mix'])} / {n(e['gosat'])} {unit}.",
            f"μ(عصر) = متوسط المتوسطات الشهرية داخل الفترة: SCIAMACHY {n(e['sci'])} {unit}، المشترك {n(e['mix'])} {unit}، GOSAT {n(e['gosat'])} {unit}؛ الفرق الكلي {n(e['gosat']-e['sci'])} {unit} على مدى 11 سنة.",
            f"μ(era) = mean of the monthly global means inside the period: SCIAMACHY {n(e['sci'])} {unit}, overlap {n(e['mix'])} {unit}, GOSAT {n(e['gosat'])} {unit}; total difference {n(e['gosat']-e['sci'])} {unit} over 11 years.",
            "نسبة الفترات إلى الأجهزة استنتاج من عمر المهمات (SCIAMACHY حتى 2012 وGOSAT من 2009) وليست معلَنة داخل الملف الشبكي؛ والفرق بين العصور يخلط الاتجاه الزمني بتغيّر الجهاز.",
            "Mapping eras to instruments is inferred from mission lifetimes (SCIAMACHY to 2012, GOSAT from 2009), not declared inside the gridded file; the era differences mix the time trend with the instrument change.",
            f"الارتفاع من {n(e['sci'])} إلى {n(e['gosat'])} {unit} يوافق معدل {n((e['gosat']-e['sci'])/11)} {unit}/سنة، وهو قريب من الاتجاه الخطي المحسوب ({n(GLOB[gas]['trend']['slope_yr'])} {unit}/سنة)، أي أن معظم الفرق بين العصور هو الزمن نفسه وليس قفزة جهاز.",
            f"The rise from {n(e['sci'])} to {n(e['gosat'])} {unit} equals {n((e['gosat']-e['sci'])/11)} {unit}/year, close to the fitted linear trend ({n(GLOB[gas]['trend']['slope_yr'])} {unit}/year), so most of the era difference is time itself rather than an instrument jump.",
            f"يقيس هذا الرقم مستوى الغاز في كل حقبة من حياة الأقمار. التشبيه: كأنك تقارن متوسط دخل أسرة في ثلاث فترات بميزان مختلف كل مرة. الأرقام من متوسطات الفترات في الملف، ويهم لأن تغيّر الجهاز قد يخلق قفزة زائفة في أي سلسلة زمنية مدمجة.",
            f"This compares the gas level in each era of the satellite record. Think of comparing a household's income across three periods weighed on three different scales. The numbers are period means from the file, and it matters because a change of instrument can create a false step in any merged series.")
        r = GLOB[gas]["era_resid"]; unit = UNIT[gas]
        b.add(
            f"اختبار القفزة عند تغيّر الجهاز في {GAS_AR[gas]}",
            f"Step test at the instrument change for {GAS_EN[gas]}",
            f"المؤشر: متوسط بواقي الاتجاه الخطي لكل عصر · المكان: الكرة الأرضية · الفترات: 2003–2008 / 2009–2011 / 2012–2014 · القيم: {sg(r['sci'],3)} / {sg(r['mix'],3)} / {sg(r['gosat'],3)} {unit}.",
            f"Indicator: mean residual from the linear fit per era · Place: whole globe · Periods: 2003–2008 / 2009–2011 / 2012–2014 · Values: {sg(r['sci'],3)} / {sg(r['mix'],3)} / {sg(r['gosat'],3)} {unit}.",
            f"rᵢ = aᵢ − (α + β·tᵢ)، ثم r̄(عصر) = متوسط rᵢ داخل العصر = {sg(r['sci'],3)} ثم {sg(r['mix'],3)} ثم {sg(r['gosat'],3)} {unit}.",
            f"rᵢ = aᵢ − (α + β·tᵢ), then r̄(era) = mean of rᵢ inside the era = {sg(r['sci'],3)}, then {sg(r['mix'],3)}, then {sg(r['gosat'],3)} {unit}.",
            "يفترض أن الاتجاه الخطي يصف المسار الحقيقي؛ أي انحناء أو انفجار بركاني أو سنة النينيو يظهر كباقٍ ويُنسب خطأً إلى الجهاز إن تزامن مع حدود العصور.",
            "Assumes the straight line describes the true path; any curvature, volcanic episode or El Niño year shows up as a residual and would be misread as an instrument effect if it happens to fall on an era boundary.",
            f"أكبر قفزة بين عصرين هي {n(abs(r['gosat']-r['mix']),3)} {unit} بين المشترك وGOSAT، وهي {'أكبر' if abs(r['gosat']-r['mix']) > QUAL[gas]['stderr_median'] else 'أصغر'} من الخطأ المعياري الوسيط ({n(QUAL[gas]['stderr_median'])} {unit})؛ أي أن {'أثراً منهجياً محتملاً يستحق التنبيه' if abs(r['gosat']-r['mix']) > QUAL[gas]['stderr_median'] else 'لا دليل قوي على قفزة منهجية'}.",
            f"The largest step between eras is {n(abs(r['gosat']-r['mix']),3)} {unit} between the overlap and GOSAT, {'larger' if abs(r['gosat']-r['mix']) > QUAL[gas]['stderr_median'] else 'smaller'} than the median retrieval standard error ({n(QUAL[gas]['stderr_median'])} {unit}), so {'a possible systematic effect deserves a flag' if abs(r['gosat']-r['mix']) > QUAL[gas]['stderr_median'] else 'there is no strong evidence of a systematic step'}.",
            f"يقيس هذا الرقم هل تغيّر المستوى فجأة عند تغيّر القمر الصناعي. التشبيه: كأنك تزن نفس الشخص بميزانين فتجد فرقاً ثابتاً. الأرقام من بواقي الخط المستقيم، ويهم لأن أي قفزة غير مُفسّرة تعني أن جزءاً من «الاتجاه» قد يكون أثراً للأداة.",
            f"This asks whether the level jumped when the satellite changed. Think of weighing the same person on two scales and finding a fixed offset. The numbers are residuals from the straight line, and it matters because an unexplained step would mean part of the 'trend' may be an artefact of the instrument.")

    # relationships
    b.section("rel", "علاقات ومقارنات", "Relationships and cross-checks")
    rel = REL
    r = rel["global_corr_co2_ch4"]
    b.add(
        "الارتباط بين ثاني أكسيد الكربون والميثان عالمياً",
        "Correlation between column CO2 and methane globally",
        f"المؤشر: معامل ارتباط بيرسون بين المتوسطين الشهريين العالميين · المكان: الكرة الأرضية · الفترة: 144 شهراً · القيمة: r = {n(r,3)}.",
        f"Indicator: Pearson correlation of the two global monthly series · Place: whole globe · Period: 144 months · Value: r = {n(r,3)}.",
        f"r = Σ(xᵢ−x̄)(yᵢ−ȳ) / √(Σ(xᵢ−x̄)²·Σ(yᵢ−ȳ)²) = {n(r,3)} باستخدام 144 زوجاً شهرياً.",
        f"r = Σ(xᵢ−x̄)(yᵢ−ȳ) / √(Σ(xᵢ−x̄)²·Σ(yᵢ−ȳ)²) = {n(r,3)} over 144 monthly pairs.",
        "الارتباط يقيس التزامن لا السببية؛ الغازان يتشاركان اتجاهاً صاعداً ودورة موسمية مختلفة الطور، فالارتباط المرتفع يعكس أساساً الاتجاه المشترك لا علاقة مباشرة.",
        "Correlation measures co-movement, not causation; the two gases share a rising trend but differ in seasonal phase, so the high value mostly reflects the common trend rather than a direct link.",
        f"r = {n(r,3)} يعني أن نحو {n(100*r*r,1)}% من تباين أحدهما يفسّره الآخر خطياً، وأغلب ذلك الاتجاه الصاعد المشترك؛ ولذلك لا يجوز استخدام أحدهما كبديل عن الآخر عند دراسة الموسمية.",
        f"r = {n(r,3)} means about {n(100*r*r,1)}% of one series' variance is explained linearly by the other, mostly through the shared upward trend; so neither can substitute for the other when studying seasonality.",
        "يقيس هذا الرقم مدى تحرك الغازين معاً. التشبيه: كأنك تلاحظ أن مبيعات المظلات والمعاطف ترتفع معاً في السنة بسبب الموسم لا لأن إحداهما تسبب الأخرى. الأرقام من السلسلتين العالميتين، ويهم لأن الارتباط العالي يخفي اختلافاً موسمياً حقيقياً.",
        "This measures how closely the two gases move together. Think of umbrella and coat sales both rising over a year because of the season, not because one causes the other. The numbers are the two global series, and it matters because a high correlation hides a real seasonal difference.")
    for label, key, month in (("أول شهر", "spatial_corr_first_month", "2003-01"), ("آخر شهر", "spatial_corr_last_month", "2014-12")):
        v = rel[key]
        b.add(
            f"الارتباط المكاني بين الغازين في {label} ({month})",
            f"Spatial correlation of the two gases in {label.replace('أول شهر','the first month').replace('آخر شهر','the last month')} ({month})",
            f"المؤشر: ارتباط بيرسون بين قيم الخلايا نفسها للغازين · المكان: كل خلايا الشبكة · الشهر: {month} · القيمة: r = {n(v,3)}.",
            f"Indicator: Pearson correlation between the two gases over the same cells · Place: all grid cells · Month: {month} · Value: r = {n(v,3)}.",
            f"r = {n(v,3)} محسوباً على أزواج الخلايا التي تحتوي قياساً للغازين معاً في {month}.",
            f"r = {n(v,3)} computed over cell pairs holding a valid retrieval for both gases in {month}.",
            "يقارن قيماً في الشهر نفسه فقط؛ الفرق في تغطية الغازين يعني أن الأزواج المستخدمة أقل من كل الخلايا، وأن الاختلاف في الأجهزة والاسترجاع يبقى جزءاً من الصورة.",
            "Compares values within one month only; the differing coverage of the two gases means the usable pairs are a subset of cells, and differences in retrieval and instrument remain part of the picture.",
            f"r = {n(v,3)} في {month} يعني أن التوزيع المكاني للغازين متشابه جزئياً فقط: ثاني أكسيد الكربون يغلب عليه الهواء المخلوط، والميثان يظهر فيه أثر المصادر الإقليمية بقوة أكبر.",
            f"r = {n(v,3)} in {month} means the two spatial patterns are only partly alike: CO2 is dominated by well-mixed air, while methane carries a stronger regional source imprint.",
            "يقيس هذا الرقم هل الخلايا التي فيها ثاني أكسيد كربون مرتفع هي نفسها التي فيها ميثان مرتفع. التشبيه: كأنك تقارن خريطة ضوضاء المدينة بخريطة ازدحامها. الأرقام من الشبكة نفسها في شهر واحد، ويهم لأنه يميز الغاز المخلوط جيداً عن الغاز ذي المصادر المحلية.",
            "This asks whether the cells high in CO2 are also high in methane. Think of comparing a city's noise map with its traffic map. The numbers come from the same grid in one month, and it matters because it separates a well-mixed gas from one with local sources.")
    b.add(
        "نسبة ثاني أكسيد الكربون إلى الميثان عالمياً بين 2003 و2014",
        "Global CO2-to-methane ratio between 2003 and 2014",
        f"المؤشر: نسبة المتوسطين العالميين · المكان: الكرة الأرضية · السنوات: 2003 و2014 · القيم: {n(rel['global_ratio_first'],4)} ثم {n(rel['global_ratio_last'],4)}.",
        f"Indicator: ratio of the two global means · Place: whole globe · Years: 2003 and 2014 · Values: {n(rel['global_ratio_first'],4)} then {n(rel['global_ratio_last'],4)}.",
        f"R = μ(CO2)/μ(CH4) = {n(GLOB['xco2']['monthly'][0])}/{n(GLOB['xch4']['monthly'][0])} = {n(rel['global_ratio_first'],4)} في 2003-01، و{n(GLOB['xco2']['monthly'][-1])}/{n(GLOB['xch4']['monthly'][-1])} = {n(rel['global_ratio_last'],4)} في 2014-12.",
        f"R = μ(CO2)/μ(CH4) = {n(GLOB['xco2']['monthly'][0])}/{n(GLOB['xch4']['monthly'][0])} = {n(rel['global_ratio_first'],4)} in 2003-01 and {n(GLOB['xco2']['monthly'][-1])}/{n(GLOB['xch4']['monthly'][-1])} = {n(rel['global_ratio_last'],4)} in 2014-12.",
        "النسبة تجمع غازين بوحدات مختلفة (ppm وppb)، فهي مقياس نسبي فقط ولا تعني كتلة أو أثراً إشعاعياً؛ كما أنها تتأثر بالموسمية لأن طور الشهرين مختلف.",
        "The ratio mixes two gases in different units (ppm and ppb); it is a relative index only, not a mass or a radiative effect, and it is sensitive to seasonality because the two cycles differ in phase.",
        f"ارتفعت النسبة من {n(rel['global_ratio_first'],4)} إلى {n(rel['global_ratio_last'],4)}، أي أن ثاني أكسيد الكربون نما أسرع نسبياً من الميثان في هذه الفترة ({n(100*(rel['global_ratio_last']/rel['global_ratio_first']-1),2)}%)، وهو ما يتفق مع اتجاه 2.04 ppm/سنة مقابل 5.62 ppb/سنة.",
        f"The ratio rose from {n(rel['global_ratio_first'],4)} to {n(rel['global_ratio_last'],4)}, so CO2 grew relatively faster than methane over the period ({n(100*(rel['global_ratio_last']/rel['global_ratio_first']-1),2)}%), consistent with 2.04 ppm/year against 5.62 ppb/year.",
        "يقيس هذا الرقم أي الغازين يزيد أسرع بالنسبة لمستواه. التشبيه: كأنك تقارن نسبة الدقيق إلى السكر في وصفة تتغيّر. الأرقام من متوسطين عالميين، ويهم لأن نسب الغازات تحدد أثرها المناخي النسبي لا قيمها المطلقة.",
        "This asks which gas is rising faster relative to its own level. Think of the flour-to-sugar ratio in a recipe that keeps changing. The numbers are two global means, and it matters because ratios, not absolute values, set the relative climate effect.")
    for gas in ("xco2", "xch4"):
        gr = rel["grad"][gas]; unit = UNIT[gas]
        b.add(
            f"الفرق بين نصفَي الكرة في {GAS_AR[gas]}، 2014",
            f"North–south difference in {GAS_EN[gas]}, 2014",
            f"المؤشر: متوسط خطوط العرض الوسطى شمالاً ناقص جنوباً · المكان: 30–60 شمالاً و30–60 جنوباً · السنة: 2014 · القيمة: {sg(gr['north']-gr['south'])} {unit} (شمال {n(gr['north'])}، جنوب {n(gr['south'])}).",
            f"Indicator: northern mid-latitudes minus southern mid-latitudes · Place: 30–60°N and 30–60°S · Year: 2014 · Value: {sg(gr['north']-gr['south'])} {unit} (north {n(gr['north'])}, south {n(gr['south'])}).",
            f"Δ = μ(30–60 شمالاً) − μ(30–60 جنوباً) = {n(gr['north'])} − {n(gr['south'])} = {sg(gr['north']-gr['south'])} {unit} لسنة 2014 كاملة.",
            f"Δ = μ(30–60°N) − μ(30–60°S) = {n(gr['north'])} − {n(gr['south'])} = {sg(gr['north']-gr['south'])} {unit} for the full year 2014.",
            "يقارن نطاقَي عرض متساويين في المساحة تقريباً، لكن التغطية تختلف بينهما (المحيطات الجنوبية أقل قياساً)، والفرق يعكس مصادر نصف الكرة الشمالي وليس فقط الغلاف المخلوط.",
            "Compares two latitude bands of similar area, but their sampling differs (the Southern Ocean is measured less), and the difference reflects Northern Hemisphere sources rather than only the well-mixed background.",
            f"الشمال أعلى بـ{sg(gr['north']-gr['south'])} {unit}، وهو فرق أكبر بكثير من الخطأ المعياري الوسيط ({n(QUAL[gas]['stderr_median'])} {unit})، ما يعني أن التوزيع المكاني للغاز غير منتظم وأن نصف الكرة الشمالي مصدر صافٍ في هذه الفترة.",
            f"The north is {sg(gr['north']-gr['south'])} {unit} higher, far above the median retrieval standard error ({n(QUAL[gas]['stderr_median'])} {unit}), so the gas is not evenly mixed and the Northern Hemisphere is a net source over this period.",
            f"يقيس هذا الرقم عدم انتظام توزيع الغاز بين نصفَي الكرة. التشبيه: كأنك تجد هواء مطبخ أكثر دخاناً من غرفة النوم. الأرقام من متوسطَي نطاقَي عرض، ويهم لأن الغاز المخلوط تماماً كان يجب أن يتساوى شمالاً وجنوباً.",
            f"This measures how unevenly the gas is spread between the hemispheres. Think of kitchen air being smokier than bedroom air. The numbers are two latitude-band means, and it matters because a perfectly mixed gas would read the same north and south.")
    # Egypt vs global anomaly correlation
    eg = REGIONS["EGY"]["xco2"]
    b.add(
        "مدى تتبّع مصر للمتوسط العالمي",
        "How closely Egypt tracks the global mean",
        f"المؤشر: ارتباط بيرسون بين متوسط مصر الشهري والمتوسط العالمي · المكان: مصر · الفترة: 143 شهراً · القيمة: r = {n(eg['corr_global'],3)}.",
        f"Indicator: Pearson correlation of Egypt's monthly mean with the global monthly mean · Place: Egypt · Period: 143 months · Value: r = {n(eg['corr_global'],3)}.",
        f"r = {n(eg['corr_global'],3)} بين السلسلتين الشهريتين (مصر {eg['months_with_data']} شهراً، العالم 144 شهراً، والزوج المتاح 143).",
        f"r = {n(eg['corr_global'],3)} between the two monthly series (Egypt has {eg['months_with_data']} months, the globe 144, giving 143 pairs).",
        "الارتباط العالي يعني أن مصر تتحرك مع الخلفية العالمية، ولا يعني أن انبعاثاتها المحلية غير مؤثرة؛ الأثر المحلي يظهر في الفارق الصغير عن المتوسط العالمي (+1.13 ppm) لا في شكل المنحنى.",
        "The high correlation means Egypt moves with the global background; it does not mean local emissions are irrelevant. The local imprint appears in the small offset from the global mean (+1.13 ppm), not in the shape of the curve.",
        f"r = {n(eg['corr_global'],3)} مع المتوسط العالمي، أي أن {n(100*eg['corr_global']**2,1)}% من تباين السلسلة المصرية يفسّره المتوسط العالمي؛ ويبقى الفارق المتوسط (+1.13 ppm) هو الإشارة المحلية الوحيدة القابلة للفصل.",
        f"r = {n(eg['corr_global'],3)} with the global mean, so {n(100*eg['corr_global']**2,1)}% of the variance of the Egyptian series is explained by the global mean; the average offset (+1.13 ppm) is the only separable local signal.",
        "يقيس هذا الرقم هل الهواء فوق مصر يتبع العالم أم يختلف عنه. التشبيه: كأنك تقارن حرارة مدينة بحرارة الكوكب فتجدها تتحرك معها لكن بمستوى أعلى قليلاً. الأرقام من السلسلتين، ويهم لأن الفرق الصغير هو ما يمكن نسبته إلى المكان.",
        "This asks whether the air above Egypt follows the world or diverges from it. Think of a city's temperature tracking the global one but sitting slightly higher. The numbers are the two series, and it matters because the small difference is all that can be attributed to the place.")
