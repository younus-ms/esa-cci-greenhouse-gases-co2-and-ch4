from anat import Builder, REGIONS


def build(b: Builder):
    b.section("arab", "المنطقة العربية والجوار", "Arab region and neighbours")
    a = REGIONS["ARAB"]
    b.trend("ARAB", a, "xco2")
    b.trend("ARAB", a, "xch4")
    b.seasonal("ARAB", a, "xco2")
    b.gap("ARAB", a, "xco2")
    b.coverage("ARAB", a, "xco2")
    for rid in ("ARAB_PEN", "GULF", "MASHREQ", "MAGHREB", "NILE_BASIN", "HORN"):
        b.annual_mean(rid, REGIONS[rid], "xco2", 2014)
        b.trend(rid, REGIONS[rid], "xco2")
    for rid in ("SAU", "IRQ", "ARE", "YEM", "OMN", "KWT", "LBY", "DZA", "MAR", "TUN", "SDN", "SOM"):
        b.annual_mean(rid, REGIONS[rid], "xco2", 2014)
    for rid in ("SAU", "IRQ"):
        b.gap(rid, REGIONS[rid], "xco2")
    for rid in ("TUR", "GRC", "TCD", "NER", "ETH", "KEN", "NGA"):
        b.annual_mean(rid, REGIONS[rid], "xco2", 2014)
