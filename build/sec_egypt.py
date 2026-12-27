from anat import Builder, GLOB, REGIONS


def build(b: Builder):
    b.section("egy", "مصر", "Egypt")
    e = REGIONS["EGY"]
    for y in (2003, 2006, 2009, 2010, 2012, 2014):
        b.annual_mean("EGY", e, "xco2", y)
    b.trend("EGY", e, "xco2")
    b.trend("EGY", e, "xch4")
    b.seasonal("EGY", e, "xco2")
    b.seasonal("EGY", e, "xch4")
    b.gap("EGY", e, "xco2")
    b.gap("EGY", e, "xch4")
    b.coverage("EGY", e, "xco2")
    for y in (2010, 2011, 2014):
        b.yoy("EGY", e, "xco2", y)
    b.yoy("EGY", e, "xch4", 2014)

    c = REGIONS["CAIRO"]
    b.annual_mean("CAIRO", c, "xco2", 2014,
                  extra_ar=" خلية القاهرة هي الأقرب لمركز المدينة على شبكة 5°×5°، ولا تمثل المدينة نفسها.",
                  extra_en=" The Cairo cell is the nearest 5° cell to the city centre; it is not the city itself.")
    b.trend("CAIRO", c, "xco2")
    for rid in ("EGY_NILE", "EGY_DESERT_W", "EGY_UPPER", "EGY_COAST", "ASWAN", "EGY_WIDE"):
        b.annual_mean(rid, REGIONS[rid], "xco2", 2014)
