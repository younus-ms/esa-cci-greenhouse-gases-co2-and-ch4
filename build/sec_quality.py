from anat import Builder, GLOB, REGIONS, QUAL, MONTHS, n, sg, UNIT, UNIT_AR, GAS_AR, GAS_EN


def build(b: Builder):
    b.section("qual", "جودة البيانات والتغطية", "Data quality and coverage")
    q = QUAL
    x, m = q["xco2"], q["xch4"]
    tot = x["cells_total"]

    b.add(
        "نسبة الشبكة المملوءة بقياس ثاني أكسيد الكربون",
        "Share of the grid that holds a CO2 retrieval",
        f"المؤشر: نسبة الخلايا الصالحة في الشبكة · المكان: الكرة الأرضية · الفترة: 2003–2014 · القيمة: {x['cells_valid']:,} من {tot:,} خلية-شهر ({n(100*x['frac_valid'],2)}%).",
        f"Indicator: share of valid cell-months in the grid · Place: whole globe · Period: 2003–2014 · Value: {x['cells_valid']:,} of {tot:,} cell-months ({n(100*x['frac_valid'],2)}%).",
        f"C = {x['cells_valid']:,}/{tot:,} = {n(100*x['frac_valid'],2)}%، أي {x['cells_missing']:,} خلية-شهر بلا قياس (قيمة الحشو 1e20 في الملف).",
        f"C = {x['cells_valid']:,}/{tot:,} = {n(100*x['frac_valid'],2)}%, leaving {x['cells_missing']:,} cell-months without a retrieval (fill value 1e20 in the file).",
        "الخلية تُعدّ صالحة إذا وُجد قياس واحد على الأقل؛ النسبة لا تقول إن القياس ممثل إحصائي للخلية، ولا تُملأ الفجوات تقديرياً في هذا التطبيق.",
        "A cell counts as valid with at least one retrieval; the share says nothing about representativeness, and no gap is filled by estimation in this app.",
        f"أقل من ربع الشبكة ({n(100*x['frac_valid'],1)}%) يحمل قياساً، ما يعني أن كل خريطة هنا تُظهر أين نُظر فعلاً؛ ولذلك تُقرأ المقارنات المكانية بحدود التغطية لا كصورة كاملة للكوكب.",
        f"Under a quarter of the grid ({n(100*x['frac_valid'],1)}%) holds a retrieval, so every map here shows where the instrument actually looked; spatial comparisons must be read within those limits, not as a complete picture of the planet.",
        "يقيس هذا الرقم كم من الشبكة مملوء بالقياس. التشبيه: كأنك تفتح صورة فتجد ثلاثة أرباعها أسود. الرقم من عدّ الخلايا في الملف، ويهم لأن كل تحليل هنا يقف على القياس المتاح فقط.",
        "This counts how much of the grid is filled with a retrieval. Think of opening a photograph and finding three quarters of it black. The count comes from the file itself, and it matters because every analysis here stands on the retrievals that exist.")

    b.add(
        "نسبة الشبكة المملوءة بقياس الميثان",
        "Share of the grid that holds a methane retrieval",
        f"المؤشر: نسبة الخلايا الصالحة لقياس الميثان · المكان: الكرة الأرضية · الفترة: 2003–2014 · القيمة: {m['cells_valid']:,} من {tot:,} ({n(100*m['frac_valid'],2)}%).",
        f"Indicator: share of valid methane cell-months · Place: whole globe · Period: 2003–2014 · Value: {m['cells_valid']:,} of {tot:,} ({n(100*m['frac_valid'],2)}%).",
        f"C = {m['cells_valid']:,}/{tot:,} = {n(100*m['frac_valid'],2)}%؛ أي أن الميثان يغطي {n(m['frac_valid']/x['frac_valid'],2)} ضعف ما يغطيه ثاني أكسيد الكربون في الشبكة نفسها.",
        f"C = {m['cells_valid']:,}/{tot:,} = {n(100*m['frac_valid'],2)}%; methane covers {n(m['frac_valid']/x['frac_valid'],2)} times as much of the same grid as CO2.",
        "الغازان لا يُقاسان من الجهاز نفسه بالضرورة ولا بالطريقة نفسها؛ اختلاف التغطية يعني أن مقارنة الاثنين مكانياً تخصّ الخلايا المشتركة فقط.",
        "The two gases are not necessarily retrieved by the same instrument or method; the coverage gap means any spatial comparison concerns the shared cells only.",
        f"تغطية الميثان {n(100*m['frac_valid'],1)}% مقابل {n(100*x['frac_valid'],1)}% لثاني أكسيد الكربون، لذلك تحليلات الميثان هنا أكثر تمثيلاً مكانياً، وتحليلات ثاني أكسيد الكربون تحتاج حذراً أكبر في المناطق القطبية والصحاري.",
        f"Methane coverage is {n(100*m['frac_valid'],1)}% against {n(100*x['frac_valid'],1)}% for CO2, so the methane analyses here are better sampled spatially, while the CO2 analyses need more caution over polar and desert areas.",
        "يقيس هذا الرقم كم تُغطي شبكة الميثان. التشبيه: كأنك تقارن شبكة تغطية هاتف لشركتين. الرقم من الملف، ويهم لأن الغاز الأفضل تغطية يعطي خرائط أوثق.",
        "This counts how much of the grid methane covers. Think of comparing two phone networks' coverage maps. The number comes from the file, and it matters because the better-covered gas yields more trustworthy maps.")

    for gas, lab, lab_en in (("xco2", "ثاني أكسيد الكربون", "CO2"), ("xch4", "الميثان", "methane")):
        gq = q[gas]
        cells_per_month = 36 * 72
        imin = gq["per_month_valid"].index(gq["per_month_min"])
        imax = gq["per_month_valid"].index(gq["per_month_max"])
        b.add(
            f"أسوأ وأفضل شهر تغطيةً في {GAS_AR[gas]}",
            f"Thinnest and richest month of {GAS_EN[gas]} coverage",
            f"المؤشر: عدد الخلايا الصالحة في الشهر · المكان: الكرة الأرضية · الشهر: {MONTHS[imin]} و{MONTHS[imax]} · القيم: {gq['per_month_min']} و{gq['per_month_max']} خلية من {cells_per_month}.",
            f"Indicator: valid cells in a single month · Place: whole globe · Months: {MONTHS[imin]} and {MONTHS[imax]} · Values: {gq['per_month_min']} and {gq['per_month_max']} cells out of {cells_per_month}.",
            f"min/max على 144 شهراً = {gq['per_month_min']} ({MONTHS[imin]}) و{gq['per_month_max']} ({MONTHS[imax]})، أي {n(100*gq['per_month_min']/cells_per_month,1)}% و{n(100*gq['per_month_max']/cells_per_month,1)}% من الشبكة.",
            f"min/max over 144 months = {gq['per_month_min']} ({MONTHS[imin]}) and {gq['per_month_max']} ({MONTHS[imax]}), i.e. {n(100*gq['per_month_min']/cells_per_month,1)}% and {n(100*gq['per_month_max']/cells_per_month,1)}% of the grid.",
            "عدد الخلايا الصالحة يتغيّر مع مسار القمر وطريقة الاسترجاع والفلترة؛ الشهر ذو التغطية الأقل لا يعني غازاً أقل بل رصداً أقل.",
            "Valid cells vary with the satellite track, retrieval settings and filtering; a thinner month means fewer observations, not less gas.",
            f"تتغيّر التغطية الشهرية بمعامل {n(gq['per_month_max']/max(gq['per_month_min'],1),1)} بين أسوأ شهر وأفضله، وهو ما يفسّر تقلّب المتوسطات الشهرية العالمية بمقدار جزء من ضجيج القياس لا أكثر.",
            f"Monthly coverage varies by a factor of {n(gq['per_month_max']/max(gq['per_month_min'],1),1)} between the thinnest and richest month, which is why the global monthly mean wobbles by a fraction of the retrieval noise rather than by real atmospheric change.",
            f"يقيس هذا الرقم كيف يتغيّر عدد القياسات من شهر لآخر. التشبيه: كأنك تحصي عدد كاميرات المرور العاملة كل ليلة. الأرقام من عدّ الخلايا شهرياً، ويهم لأن الشهور الفقيرة تعطي متوسطاً أقل ثباتاً.",
            f"This shows how the number of retrievals changes month to month. Think of counting how many traffic cameras are working each night. The counts come from the grid month by month, and it matters because thin months give less stable means.")

    rows_absent = x["polar_rows_absent"]
    b.add(
        "خطوط العرض التي لا يوجد فيها قياس ثاني أكسيد كربون",
        "Latitude rows with no CO2 retrieval at all",
        f"المؤشر: صفوف عرض خالية من أي قياس صالح · المكان: {', '.join(str(int(v)) for v in rows_absent)} درجة · الفترة: 2003–2014 · القيمة: {len(rows_absent)} صفاً من 36.",
        f"Indicator: latitude rows with no valid retrieval in any month · Place: {', '.join(str(int(v)) for v in rows_absent)} degrees · Period: 2003–2014 · Value: {len(rows_absent)} of 36 rows.",
        f"عدد الصفوف التي مجموع خلاياها الصالحة = 0 هو {len(rows_absent)}؛ والمجموع الكلي للخلايا الصالحة {x['cells_valid']:,}.",
        f"The number of rows whose total valid cells = 0 is {len(rows_absent)}; the total valid cell count is {x['cells_valid']:,}.",
        "غياب الصفوف القطبية خاصية في المنتج نفسه (استرجاع ثاني أكسيد الكربون يفشل أو يُفلتر فوق الجليد والغيوم القطبية) وليس خطأ في التطبيق؛ لا يُقدَّر أي قيمة مكانها.",
        "The missing polar rows are a property of the product (CO2 retrieval fails or is filtered over ice and polar cloud), not an app error; no value is estimated in their place.",
        f"لذلك لا توجد في هذا التطبيق أي تحليل لثاني أكسيد الكربون فوق القارة القطبية الجنوبية أو فوق 60 درجة جنوباً، وأي قراءة لخطوط العرض العليا تخصّ النطاق المتاح فقط.",
        f"So this app contains no CO2 analysis over Antarctica or south of 60°S, and any high-latitude reading refers to the available band only.",
        "يقيس هذا الرقم أين لا توجد بيانات إطلاقاً. التشبيه: كأنك تفتح أطلساً فتجد صفحة القطب فارغة. الأرقام من عدّ الخلايا في كل صف عرض، ويهم لأن الفراغ قد يُقرأ خطأً كغياب للغاز.",
        "This finds where there are no data at all. Think of an atlas with a blank page for the pole. The counts come from the grid row by row, and it matters because a blank can be misread as an absence of gas.")

    b.add(
        "عدد الأرصاد الفردية التي بُني عليها كل غاز",
        "Individual soundings behind each gas",
        f"المؤشر: مجموع الأرصاد الفردية (nobs) في كل خلية · المكان: الكرة الأرضية · الفترة: 2003–2014 · القيم: {x['nobs_total']:,} لثاني أكسيد الكربون و{m['nobs_total']:,} للميثان.",
        f"Indicator: total individual soundings (nobs) summed over cells · Place: whole globe · Period: 2003–2014 · Values: {x['nobs_total']:,} for CO2 and {m['nobs_total']:,} for methane.",
        f"N = Σ nobs = {x['nobs_total']:,} (CO2) و{m['nobs_total']:,} (CH4)؛ الشهري يتراوح بين {x['nobs_month_min']:,} و{x['nobs_month_max']:,} للثاني، وأقصى خلية {x['nobs_cell_max']:,} رصداً.",
        f"N = Σ nobs = {x['nobs_total']:,} (CO2) and {m['nobs_total']:,} (CH4); monthly totals range from {x['nobs_month_min']:,} to {x['nobs_month_max']:,} for CO2, with at most {x['nobs_cell_max']:,} soundings in one cell.",
        "الرصد الفردي في المدار ليس مستقلاً تماماً (المسار يمرّ على المنطقة نفسها)، فالعدد الكبير لا يعادل عدداً مماثلاً من القياسات المستقلة.",
        "Individual soundings along an orbit are not fully independent (the track revisits the same strip), so a large count does not equal that many independent measurements.",
        f"الميثان يملك {n(m['nobs_total']/x['nobs_total'],2)} ضعف أرصاد ثاني أكسيد الكربون، وهو ما يفسّر تغطيته الأوسع وخطأه المعياري الأكبر نسبياً ({n(q['xch4']['stderr_median'])} ppb مقابل {n(q['xco2']['stderr_median'])} ppm).",
        f"Methane has {n(m['nobs_total']/x['nobs_total'],2)} times the soundings of CO2, which explains its wider coverage and its relatively larger standard error ({n(q['xch4']['stderr_median'])} ppb against {n(q['xco2']['stderr_median'])} ppm).",
        "يقيس هذا الرقم حجم المادة الخام التي بُني عليها المتوسط. التشبيه: كأنك تعرف عدد استمارات استطلاع وراء كل نسبة. الأرقام من حقل nobs في الملف، ويهم لأن متوسطاً من عشرات الأرصاد ليس كمتوسط من آلاف.",
        "This counts the raw material behind each average. Think of knowing how many survey forms sit behind a percentage. The numbers come from the nobs field, and it matters because a mean of tens is not a mean of thousands.")

    for gas, lab, lab_en in (("xco2", "ثاني أكسيد الكربون", "CO2"), ("xch4", "الميثان", "methane")):
        gq = q[gas]
        unit = UNIT[gas]
        share = 100 * gq["cells_1_5_soundings"] / max(gq["cells_valid"], 1)
        b.add(
            f"الخلايا المبنية على أرصاد قليلة في {GAS_AR[gas]}",
            f"Cells built on very few soundings in {GAS_EN[gas]}",
            f"المؤشر: عدد الخلايا ذات 1–5 أرصاد فردية · المكان: الكرة الأرضية · الفترة: 2003–2014 · القيمة: {gq['cells_1_5_soundings']:,} خلية-شهر ({n(share,2)}% من الصالح).",
            f"Indicator: cell-months with 1–5 individual soundings · Place: whole globe · Period: 2003–2014 · Value: {gq['cells_1_5_soundings']:,} cell-months ({n(share,2)}% of valid).",
            f"S = {gq['cells_1_5_soundings']:,} / {gq['cells_valid']:,} = {n(share,2)}%؛ ولا توجد خلية برصد واحد فقط (العدد {gq['cells_with_single_sounding']}).",
            f"S = {gq['cells_1_5_soundings']:,} / {gq['cells_valid']:,} = {n(share,2)}%; cells with exactly one sounding number {gq['cells_with_single_sounding']}.",
            "الخلية التي تحمل رصداً واحداً أو بضعة أرصاد ليست متوسطاً مكانياً حقيقياً، بل رصداً فردياً منسوباً إلى مربع 550 كم؛ تُستخدم هنا كما هي دون تنعيم.",
            "A cell carrying one or a few soundings is not a true spatial mean but a single retrieval assigned to a 550 km square; it is used here as it stands, without smoothing.",
            f"خُمس الخلايا الصالحة تقريباً ({n(share,1)}%) مبنية على خمسة أرصاد أو أقل، وهذه هي الخلايا التي تُظهر أكبر تشتت في الخرائط؛ لذلك تُقرأ الخريطة كدلالة على النطاق لا كحقل مستمر.",
            f"About a fifth of valid cells ({n(share,1)}%) rest on five soundings or fewer, and these are the cells that scatter most on the maps; the map is therefore a guide to the range, not a continuous field.",
            "يقيس هذا الرقم هشاشة القيمة في الخلية. التشبيه: كأنك تحكم على حي كامل من شهادة شخصين. الأرقام من حقل nobs، ويهم لأن الخلايا الفقيرة هي مصدر معظم البقع الشاذة في الخريطة.",
            "This measures how fragile a cell's value is. Think of judging a whole neighbourhood from two witnesses. The numbers come from the nobs field, and it matters because thin cells produce most of the odd patches on the map.")

        b.add(
            f"عدم اليقين المعلن لقياس {GAS_AR[gas]}",
            f"Declared uncertainty of the {GAS_EN[gas]} retrieval",
            f"المؤشر: الخطأ المعياري للخلية الشهرية كما يقدّمه المنتج · المكان: الكرة الأرضية · الفترة: 2003–2014 · القيم: الوسيط {n(gq['stderr_median'])} {unit} والمئين 90 {n(gq['stderr_p90'])} {unit}.",
            f"Indicator: standard error of a monthly cell as supplied by the product · Place: whole globe · Period: 2003–2014 · Values: median {n(gq['stderr_median'])} {unit}, 90th percentile {n(gq['stderr_p90'])} {unit}.",
            f"الوسيط = {n(gq['stderr_median'])} {unit}، والمئين 90 = {n(gq['stderr_p90'])} {unit}؛ مقارنةً بمتوسط السلسلة العالمي البالغ نحو {n(GLOB[gas]['monthly'][-1])} {unit}.",
            f"Median = {n(gq['stderr_median'])} {unit}, 90th percentile = {n(gq['stderr_p90'])} {unit}, against a global series level of about {n(GLOB[gas]['monthly'][-1])} {unit}.",
            "الخطأ المعياري المعلن يغطي ضجيج الرصد والتحيزات الموسمية والإقليمية المحتملة كما يقدّرها المنتج، ولا يغطي تحيزاً منهجياً غير معروف؛ ويُفترض هنا أنه لا يتغيّر بين الخلايا.",
            "The declared standard error covers sounding noise and potential seasonal and regional biases as estimated by the product team, not unknown systematic bias; it is treated here as uniform across cells.",
            f"الفروق الأصغر من {n(gq['stderr_median'])} {unit} في هذا التطبيق لا تُقرأ كإشارة؛ وهذا هو الحد الذي يفصل بين ما يمكن قوله وما لا يمكن، مثل فارق مصر عن العالم ({sg(REGIONS['EGY'][gas]['gap'])} {unit}).",
            f"Differences smaller than {n(gq['stderr_median'])} {unit} are not read as signal here; that threshold separates what can be said from what cannot, such as Egypt's offset from the global mean ({sg(REGIONS['EGY'][gas]['gap'])} {unit}).",
            "يقيس هذا الرقم مقدار الضجيج المصاحب لكل قيمة. التشبيه: كأنك تقرأ ميزاناً مكتوباً عليه ±0.7 كجم. الأرقام من حقل stderr في الملف، ويهم لأن كل استنتاج في هذا التطبيق يجب أن يقف فوق هذا الحد.",
            "This is the noise attached to each value. Think of a scale labelled ±0.7 kg. The numbers come from the stderr field, and it matters because every conclusion here has to clear that threshold.")

    b.add(
        "بنية الملف: الشبكة والزمن والوحدات",
        "File structure: grid, time and units",
        f"المؤشر: أبعاد الشبكة والزمن ووحدة القياس · المكان: الكرة الأرضية · الفترة: {MONTHS[0]} إلى {MONTHS[-1]} · القيمة: 144 شهراً × 36 خط عرض × 72 خط طول، خلية 5°×5°.",
        f"Indicator: grid and time dimensions and the unit of the values · Place: whole globe · Period: {MONTHS[0]} to {MONTHS[-1]} · Value: 144 months × 36 latitudes × 72 longitudes, cells of 5°×5°.",
        f"144×36×72 = {144*36*72:,} خلية-شهر؛ الزمن بوحدة «أيام منذ 1990-01-01» بقيم من {n(GLOB['xco2']['monthly'][0] and 4763.5,1)} إلى 9115.5؛ الوحدة في الملف «1» (كسر جزيئي) وتُضرب في 10⁶ أو 10⁹ لتصبح ppm أو ppb.",
        f"144×36×72 = {144*36*72:,} cell-months; time is 'days since 1990-01-01' from 4763.5 to 9115.5; the file unit is '1' (mole fraction), multiplied by 10⁶ or 10⁹ to give ppm or ppb.",
        "افتراض التحويل أن القيمة كسر جزيئي في الهواء الجاف كما ينص عليه standard_name؛ أي إعادة تعريف للوحدة في المنتج ستغيّر كل الأرقام المعروضة بمقدار ثابت.",
        "The conversion assumes the value is a dry-air mole fraction as the standard_name states; any redefinition of the unit in the product would shift every displayed number by a constant factor.",
        f"التحويل ×10⁶ يعطي مدى {n(GLOB['xco2']['min']['value'])}–{n(GLOB['xco2']['max']['value'])} ppm لثاني أكسيد الكربون و{n(GLOB['xch4']['min']['value'])}–{n(GLOB['xch4']['max']['value'])} ppb للميثان، وهي قيم متسقة مع مستويات الغلاف الجوي المعروفة، ما يدعم صحة قراءة الوحدة.",
        f"The ×10⁶ conversion gives {n(GLOB['xco2']['min']['value'])}–{n(GLOB['xco2']['max']['value'])} ppm for CO2 and {n(GLOB['xch4']['min']['value'])}–{n(GLOB['xch4']['max']['value'])} ppb for methane, values consistent with known atmospheric levels, which supports reading the unit as intended.",
        "يقيس هذا الرقم بنية الملف نفسه. التشبيه: كأنك تتحقق من مقياس خريطة قبل استخدامها. الأرقام من سمات الملف، ويهم لأن أي خطأ في الوحدة أو الشبكة ينسف كل تحليل بعده.",
        "This is the file's own structure. Think of checking a map's scale before using it. The numbers come from the file attributes, and it matters because a wrong unit or grid would undermine every analysis built on it.")

    b.add(
        "حالة المنتج: مُستبدَل برقم إصدار أحدث",
        "Product status: superseded by a newer version",
        f"المؤشر: حالة النشر في كتالوج CEDA · المكان: السجلان المرجعيان للمنتجين · القيمة: «Superseded» مع بقاء التحميل متاحاً.",
        f"Indicator: publication status in the CEDA catalogue · Place: both product records · Value: 'Superseded' while downloads stay open.",
        "نص الكتالوج: حالة السجل «Superseded»، ونص README داخل المجلد يقول إن البيانات «marked as having been superseded by a newer version»؛ ومع ذلك ما زالت الملفات متاحة للتحميل اليوم.",
        "The catalogue marks the record 'Superseded', and the README inside the folder says the data are 'marked as having been superseded by a newer version'; the files still download today.",
        "أُبقيت النسخة المتاحة فعلياً كما هي بدل خلطها بنسخة أحدث غير محمّلة؛ أي مقارنة مع CRDP4 أو CCI+ خارج نطاق هذا التطبيق.",
        "The version that actually downloads is used as it stands rather than mixed with a newer one that was not downloaded; any comparison with CRDP4 or CCI+ is outside this app.",
        f"لأن السجل مستبدل، فالأرقام هنا تصف CRDP3 (2003–2014) تحديداً؛ ومن يستخدمها في نشر يجب أن يذكر الإصدار والـDOI لا اسم المشروع وحده.",
        f"Because the record is superseded, the numbers here describe CRDP3 (2003–2014) specifically; anyone publishing from them must name the version and DOI, not just the project.",
        "يقيس هذا الرقم حالة النسخة التي نعمل عليها. التشبيه: كأنك تستخدم خريطة طرق صادرة قبل عشر سنوات. المعلومة من الكتالوج وREADME، ويهم لأن الاستبدال يعني وجود نسخة أحدث لم تُستخدم هنا.",
        "This is the status of the version in use. Think of navigating with a road map issued ten years ago. The fact comes from the catalogue and README, and it matters because 'superseded' means a newer version exists and was not used here.")

    b.add(
        "خطأ في ملف التعريف: README الخاص بثاني أكسيد الكربون يصف الميثان",
        "A source error: the CO2 README describes methane",
        f"المؤشر: مطابقة نص README مع محتوى المجلد · المكان: مجلد CO2_GOS_SRFP/... وملف obs4mips/crdp_3/CO2/v100 · القيمة: الملف يذكر XCH4 ورقم سجل الميثان.",
        f"Indicator: whether the README text matches the folder it sits in · Place: the obs4mips/crdp_3/CO2/v100 folder · Value: the text names XCH4 and the methane catalogue UUID.",
        "نص الملف: العنوان «...column-average methane (XCH4)...» ورابط الكتالوج 586ae7b2… (سجل الميثان) داخل مجلد CO2، وملف مجلد الميثان مطابق له تماماً (md5 متساوٍ عند المقارنة النصية).",
        "The file's title line names 'column-average methane (XCH4)' and links catalogue UUID 586ae7b2… (the methane record) while sitting in the CO2 folder; the file in the methane folder carries the same text.",
        "لم يُصحَّح نص المصدر؛ عُرض كما هو، واستُخدمت بيانات كل مجلد حسب اسم المتغير داخل ملف NetCDF (xco2 وxch4) لا حسب README.",
        "The source text was not corrected; it is reported as found, and each folder's data were used according to the NetCDF variable name inside (xco2 and xch4), not according to the README.",
        "الخلاصة: من يقرأ README فقط قد يظن أن ملف ثاني أكسيد الكربون هو الميثان؛ الأسماء الصحيحة مثبتة داخل الملفات نفسها (title = ESA GHG CCI XCO2 CRDP3)، وهذا ما اعتُمد.",
        "So a reader relying on the README alone could take the CO2 file for methane; the authoritative labels are inside the NetCDF files themselves (title = ESA GHG CCI XCO2 CRDP3), and those were used.",
        "يقيس هذا الرقم تطابق الوصف مع المحتوى. التشبيه: كأنك تجد على علبة شاي ملصق قهوة. المعلومة من الملف نفسه، ويهم لأن الاعتماد على الوصف بدل البيانات يقلب النتائج.",
        "This checks that a description matches its content. Think of a tea tin labelled coffee. The evidence is the file itself, and it matters because trusting the label over the data inverts results.")

    b.add(
        "تعارض بين ملاحظة الوصول في README وحالة الكتالوج",
        "Conflict between the README access note and the catalogue",
        f"المؤشر: نص الوصول في README مقابل وصف الكتالوج مقابل التحميل الفعلي · المكان: نفس السجلين · القيمة: README يطلب مراسلة مكتب المساعدة، والكتالوج يقول وصول عام، والتحميل نجح بلا تسجيل.",
        f"Indicator: the README access line against the catalogue entry and an actual download · Place: the same two records · Value: README asks to contact the helpdesk, the catalogue calls the data public, and the download succeeded without an account.",
        "نص README: «Please contact the CEDA helpdesk for access to these data»؛ ونص الكتالوج: «Public data: access to these data is available to both registered and non-registered users»؛ والتجربة: تنزيل 10.46 ميغابايت بلا مصادقة.",
        "The README says 'Please contact the CEDA helpdesk for access to these data'; the catalogue says 'Public data: access to these data is available to both registered and non-registered users'; and the download of 10.46 MB completed without authentication.",
        "اعتُمد ما حدث فعلاً (تحميل عام) مع تسجيل التعارض؛ لم يُفترض وجود شرط تسجيل غير مطبّق، ولم يُستخدم أي حساب.",
        "What actually happened (an open download) is what was used, with the conflict recorded; no unenforced registration requirement was assumed and no account was used.",
        "الخلاصة: تعليمات الوصول في README قديمة أو منسوخة، والوصول الحالي عام؛ هذا لا يلغي شرط الإسناد والترخيص، وهو منشور كاملاً في شاشة المصادر.",
        "So the README's access note is stale or copied, and current access is open; that does not remove the attribution and licence terms, which are reproduced in full on the sources screen.",
        "يقيس هذا الرقم اتساق تعليمات الوصول. التشبيه: كأنك تجد لافتة «مغلق» على باب مفتوح. المعلومة من ثلاثة مصادر متعارضة، ويهم لأن معرفة ما هو مسموح فعلاً تحدد ما يمكن بناؤه.",
        "This checks whether the access instructions agree. Think of a 'closed' sign on an open door. The evidence comes from three disagreeing sources, and it matters because knowing what is actually allowed decides what can be built.")
