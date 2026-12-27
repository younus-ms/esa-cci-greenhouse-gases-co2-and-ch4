from anat import Builder, REGIONS


def build(b: Builder):
    b.section("world", "مناطق ومدن العالم", "World regions and cities")
    for rid in ("AFRICA", "EUROPE", "ASIA", "NAM", "SAM", "OCEANIA"):
        b.trend(rid, REGIONS[rid], "xco2")
    for rid in ("TROPICS", "NH_MID", "SH_MID", "ARCTIC", "NH", "SH"):
        b.annual_mean(rid, REGIONS[rid], "xco2", 2014)
    b.annual_mean("ANTARCTICA", REGIONS["ANTARCTICA"], "xch4", 2014)
    for rid in ("PACIFIC", "ATLANTIC", "INDIAN"):
        b.annual_mean(rid, REGIONS[rid], "xco2", 2014)
    for rid in ("C_BEIJING", "C_DELHI", "C_TOKYO", "C_JAKARTA", "C_MOSCOW", "C_LONDON",
                "C_LAGOS", "C_NAIROBI", "C_JOBURG", "C_SAOPAULO", "C_NEWYORK", "C_RIYADH",
                "C_DUBAI", "C_BAGHDAD", "C_MEXICO", "C_SYDNEY"):
        b.annual_mean(rid, REGIONS[rid], "xco2", 2014)
    for rid in ("C_BEIJING", "C_DELHI", "C_LAGOS", "C_JOBURG"):
        b.trend(rid, REGIONS[rid], "xco2")
