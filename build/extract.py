"""Build the analysis data from the raw ESA CCI GHG NetCDF files.

Outputs:
  data/embedded.json  compact grids for the offline app (base64)
  data/facts.json     every computed figure used by the analysis texts
"""
import base64
import json
import os
import numpy as np
from scipy.io import netcdf_file
from regions import REGIONS, YEARS

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
RAW = os.path.join(ROOT, "raw")
OUT = os.path.join(ROOT, "data")
os.makedirs(OUT, exist_ok=True)

FILES = {
    "xco2": "xco2_ghgcci_l3_v100_200301_201412.nc",
    "xch4": "xch4_ghgcci_l3_v100_200301_201412.nc",
}
SCALE = {"xco2": 1e6, "xch4": 1e9}
UNIT = {"xco2": "ppm", "xch4": "ppb"}


def load(gas):
    nc = netcdf_file(os.path.join(RAW, FILES[gas]), "r", mmap=False)
    v = np.array(nc.variables[gas].data, dtype="f8")
    nobs = np.array(nc.variables[gas + "_nobs"].data, dtype="f8")
    stderr = np.array(nc.variables[gas + "_stderr"].data, dtype="f8")
    stddev = np.array(nc.variables[gas + "_stddev"].data, dtype="f8")
    t = np.array(nc.variables["time"].data, dtype="f8")
    tb = np.array(nc.variables["time_bnds"].data, dtype="f8")
    lat = np.array(nc.variables["lat"].data, dtype="f8")
    lon = np.array(nc.variables["lon"].data, dtype="f8")
    attrs = {k: (v2.decode() if isinstance(v2, bytes) else str(v2)) for k, v2 in nc._attributes.items()}
    nc.close()
    for a in (v, stderr, stddev):
        a[a >= 1e19] = np.nan
    return dict(v=v, nobs=nobs, stderr=stderr, stddev=stddev, t=t, tb=tb, lat=lat, lon=lon, attrs=attrs)


def month_labels(t):
    # time = days since 1990-01-01, mid-month values
    base = np.datetime64("1990-01-01")
    out = []
    for d in t:
        day = base + np.timedelta64(int(round(d * 86400)), "s")
        out.append(str(day)[:7])
    return out


def cell_mask(lat, lon, boxes):
    m = np.zeros((lat.size, lon.size), dtype=bool)
    for la0, la1, lo0, lo1 in boxes:
        li = (lat >= la0) & (lat < la1)
        lj = (lon >= lo0) & (lon < lo1)
        m[np.ix_(li, lj)] = True
    return m


def series(v, mask, lat):
    """Area-weighted regional monthly mean; NaN where the box has no valid cell."""
    w = np.cos(np.deg2rad(lat))[:, None] * mask
    out = np.full(v.shape[0], np.nan)
    for i in range(v.shape[0]):
        a = v[i]
        ok = np.isfinite(a) & mask
        if ok.any():
            ww = w[ok]
            out[i] = float(np.sum(a[ok] * ww) / np.sum(ww))
    return out


def ols(x, y):
    n = x.size
    xm, ym = x.mean(), y.mean()
    sxx = np.sum((x - xm) ** 2)
    sxy = np.sum((x - xm) * (y - ym))
    b = sxy / sxx
    a = ym - b * xm
    resid = y - (a + b * x)
    ss_res = float(np.sum(resid ** 2))
    ss_tot = float(np.sum((y - ym) ** 2))
    r2 = 1 - ss_res / ss_tot if ss_tot > 0 else float("nan")
    se = float(np.sqrt(ss_res / (n - 2) / sxx)) if n > 2 else float("nan")
    return dict(slope=float(b), intercept=float(a), r2=r2, se=se, n=int(n))


def trend(years, vals):
    ok = np.isfinite(vals)
    if ok.sum() < 24:
        return None
    y = vals[ok]
    mo = np.array([int(m[5:7]) for m in MONTHS])[ok]
    # remove the average seasonal cycle, then fit a straight line
    clim = np.array([np.nanmean(y[mo == m]) if np.any(mo == m) else np.nan for m in range(1, 13)])
    anom = y - clim[mo - 1]
    x = years[ok]
    fit = ols(x, anom)
    fit["slope_yr"] = fit["slope"]
    fit["clim"] = [None if not np.isfinite(c) else float(c) for c in clim]
    return fit


def seasonal(years, vals):
    ok = np.isfinite(vals)
    if ok.sum() < 24:
        return None
    y = vals[ok]
    mo = np.array([int(m[5:7]) for m in MONTHS])[ok]
    clim = [float(np.mean(y[mo == m])) if np.any(mo == m) else float("nan") for m in range(1, 13)]
    arr = np.array(clim)
    return dict(clim=[None if not np.isfinite(c) else float(c) for c in arr],
                amp=float(np.nanmax(arr) - np.nanmin(arr)),
                peak_month=int(np.nanargmax(arr)) + 1,
                trough_month=int(np.nanargmin(arr)) + 1,
                peak_value=float(np.nanmax(arr)), trough_value=float(np.nanmin(arr)),
                months_used=int(ok.sum()))


def annual(years, vals):
    out = {}
    for yr in YEARS:
        sel = (years >= yr) & (years < yr + 1) & np.isfinite(vals)
        if sel.any():
            out[str(yr)] = dict(mean=float(np.mean(vals[sel])), months=int(sel.sum()))
    return out


def pearson(a, b):
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 6:
        return None
    return float(np.corrcoef(a[ok], b[ok])[0, 1])


DATA = {g: load(g) for g in ("xco2", "xch4")}
MONTHS = month_labels(DATA["xco2"]["t"])
LAT = DATA["xco2"]["lat"]
LON = DATA["xco2"]["lon"]
YEARS_F = np.array([int(m[:4]) + (int(m[5:7]) - 0.5) / 12 for m in MONTHS])

assert len(MONTHS) == 144, len(MONTHS)
for g in DATA:
    assert np.allclose(DATA[g]["lat"], LAT) and np.allclose(DATA[g]["lon"], LON)

facts = dict(meta=dict(months=MONTHS, lat=[float(x) for x in LAT], lon=[float(x) for x in LON],
                       years=YEARS, nmon=len(MONTHS), nlat=int(LAT.size), nlon=int(LON.size),
                       source_files={g: dict(name=FILES[g], attrs=DATA[g]["attrs"],
                                             time_units="days since 1990-01-01",
                                             time_first=float(DATA[g]["t"][0]),
                                             time_last=float(DATA[g]["t"][-1])) for g in DATA},
                       units=UNIT, scale=SCALE))

# ---------- global series and quality ----------
glob = {}
quality = {}
for g in ("xco2", "xch4"):
    v = DATA[g]["v"] * SCALE[g]
    nobs = DATA[g]["nobs"]
    stderr = DATA[g]["stderr"] * SCALE[g]
    stddev = DATA[g]["stddev"] * SCALE[g]
    gs = series(DATA[g]["v"] * SCALE[g], np.ones_like(v[0], dtype=bool), LAT)
    glob[g] = dict(monthly=[None if not np.isfinite(x) else float(x) for x in gs],
                   annual=annual(YEARS_F, gs), trend=trend(YEARS_F, gs), seasonal=seasonal(YEARS_F, gs))
    # extremes
    i_max = int(np.nanargmax(gs)); i_min = int(np.nanargmin(gs))
    glob[g]["max"] = dict(month=MONTHS[i_max], value=float(gs[i_max]))
    glob[g]["min"] = dict(month=MONTHS[i_min], value=float(gs[i_min]))
    # era means (instrument lifetime inference)
    def era_mean(a, b):
        sel = (YEARS_F >= a) & (YEARS_F < b) & np.isfinite(gs)
        return float(np.mean(gs[sel])) if sel.any() else None
    glob[g]["era"] = dict(sci=era_mean(2003, 2009), mix=era_mean(2009, 2012), gosat=era_mean(2012, 2015))
    # year-over-year change of the annual mean
    yoy = {}
    ann = glob[g]["annual"]
    yrs = sorted(ann)
    for a, b in zip(yrs, yrs[1:]):
        yoy[b] = dict(delta=ann[b]["mean"] - ann[a]["mean"],
                      pct=100 * (ann[b]["mean"] / ann[a]["mean"] - 1))
    glob[g]["yoy"] = yoy
    # residuals from the linear trend, averaged per instrument era
    tr = glob[g]["trend"]
    if tr:
        ok = np.isfinite(gs)
        mo = np.array([int(m[5:7]) for m in MONTHS])
        clim = np.array([np.nanmean(gs[ok & (mo == m)]) if np.any(ok & (mo == m)) else np.nan for m in range(1, 13)])
        anom = gs - clim[mo - 1]
        resid = anom - (tr["intercept"] + tr["slope"] * YEARS_F)
        def rm(a, b):
            sel = (YEARS_F >= a) & (YEARS_F < b) & np.isfinite(resid)
            return float(np.mean(resid[sel])) if sel.any() else None
        glob[g]["era_resid"] = dict(sci=rm(2003, 2009), mix=rm(2009, 2012), gosat=rm(2012, 2015))
    # coverage
    valid = np.isfinite(v)
    per_month = valid.sum(axis=(1, 2))
    per_lat = valid.sum(axis=(0, 2))
    quality[g] = dict(
        cells_total=int(v[0].size), cells_valid=int(valid.sum()),
        cells_missing=int((~valid).sum()),
        frac_valid=float(valid.sum() / valid.size),
        per_month_valid=[int(x) for x in per_month],
        per_month_min=int(per_month.min()), per_month_max=int(per_month.max()),
        months_zero=int((per_month == 0).sum()),
        per_lat_valid=[int(x) for x in per_lat],
        lat_rows_empty=[float(LAT[i]) for i in range(LAT.size) if per_lat[i] == 0],
        nobs_total=int(np.nansum(nobs)),
        nobs_month_min=int(nobs.sum(axis=(1, 2)).min()), nobs_month_max=int(nobs.sum(axis=(1, 2)).max()),
        nobs_cell_max=int(nobs.max()),
        value_min=float(np.nanmin(v)), value_max=float(np.nanmax(v)),
        stderr_median=float(np.nanmedian(stderr)), stderr_p90=float(np.nanpercentile(stderr, 90)),
        stddev_median=float(np.nanmedian(stddev)),
        cells_with_single_sounding=int(np.sum(np.isfinite(v) & (nobs == 1))),
        cells_1_5_soundings=int(np.sum(np.isfinite(v) & (nobs >= 1) & (nobs <= 5))),
        per_month_nobs=[int(x) for x in nobs.sum(axis=(1, 2))],
        first_month=MONTHS[int(np.argmax(per_month > 0))],
        polar_rows_absent=[float(x) for x in LAT[np.abs(LAT) > 60] if per_lat[list(LAT).index(x)] == 0],
    )
facts["global"] = glob
facts["quality"] = quality

# ---------- regions ----------
regions = {}
for r in REGIONS:
    mask = cell_mask(LAT, LON, r["boxes"])
    entry = dict(id=r["id"], kind=r["kind"], ar=r["ar"], en=r["en"], boxes=r["boxes"],
                 cells=int(mask.sum()), lat_cells=[float(x) for x in LAT[np.ix_(mask.any(axis=1))]],
                 lon_cells=[float(x) for x in LON[np.ix_(mask.any(axis=0))]])
    for g in ("xco2", "xch4"):
        v = DATA[g]["v"] * SCALE[g]
        s = series(DATA[g]["v"] * SCALE[g], mask, LAT)
        acells = {}
        for yr in YEARS:
            sel = (YEARS_F >= yr) & (YEARS_F < yr + 1)
            acells[str(yr)] = int(np.sum(np.isfinite(v[sel]) & mask))
        entry[g] = dict(
            months_with_data=int(np.isfinite(s).sum()),
            annual_cells=acells,
            valid_cells=int(np.sum(np.isfinite(v) & mask)),
            monthly=[None if not np.isfinite(x) else float(x) for x in s],
            annual=annual(YEARS_F, s), trend=trend(YEARS_F, s), seasonal=seasonal(YEARS_F, s),
            mean=float(np.nanmean(s)) if np.isfinite(s).any() else None,
        )
    # gap to globe in the last common year, correlation of anomalies
    for g in ("xco2", "xch4"):
        a = entry[g]["annual"]; ga = glob[g]["annual"]
        common = sorted(set(a) & set(ga))
        if common:
            yr = common[-1]
            entry[g]["gap_year"] = yr
            entry[g]["gap"] = a[yr]["mean"] - ga[yr]["mean"]
        gm = np.array([np.nan if x is None else x for x in glob[g]["monthly"]])
        rm = np.array([np.nan if x is None else x for x in entry[g]["monthly"]])
        entry[g]["corr_global"] = pearson(rm, gm)
    regions[r["id"]] = entry
facts["regions"] = regions

# ---------- relationships ----------
rel = {}
gm_co2 = np.array([np.nan if x is None else x for x in glob["xco2"]["monthly"]])
gm_ch4 = np.array([np.nan if x is None else x for x in glob["xch4"]["monthly"]])
rel["global_corr_co2_ch4"] = pearson(gm_co2, gm_ch4)
rel["global_ratio_first"] = float(gm_co2[0] / gm_ch4[0])
rel["global_ratio_last"] = float(gm_co2[-1] / gm_ch4[-1])
# same-month spatial correlation across cells, first and last month
v1 = DATA["xco2"]["v"][0] * 1e6; v2 = DATA["xch4"]["v"][0] * 1e9
rel["spatial_corr_first_month"] = pearson(v1.ravel(), v2.ravel())
v1 = DATA["xco2"]["v"][-1] * 1e6; v2 = DATA["xch4"]["v"][-1] * 1e9
rel["spatial_corr_last_month"] = pearson(v1.ravel(), v2.ravel())
# north-south gradient in the last year
def latband(g, a, b, yr):
    v = DATA[g]["v"] * SCALE[g]
    m = np.zeros_like(v[0], dtype=bool)
    m[(LAT >= a) & (LAT < b), :] = True
    s = series(v, m, LAT)
    sel = (YEARS_F >= yr) & (YEARS_F < yr + 1) & np.isfinite(s)
    return float(np.mean(s[sel])) if sel.any() else None
rel["grad"] = {g: dict(north=latband(g, 30, 60, 2014), south=latband(g, -60, -30, 2014)) for g in ("xco2", "xch4")}
facts["rel"] = rel

# ---------- embedded payload ----------
def enc_u16(arr, offset, scale, missing=65535):
    a = np.where(np.isfinite(arr), np.round(arr * scale) - offset, missing)
    a = np.clip(a, 0, missing).astype("<u2")
    return base64.b64encode(a.tobytes()).decode("ascii")

def enc_u8(arr, cap=255):
    a = np.where(np.isfinite(arr), np.minimum(arr, cap), 0).astype("u1")
    return base64.b64encode(a.tobytes()).decode("ascii")

emb = dict(
    meta=dict(nmon=len(MONTHS), nlat=int(LAT.size), nlon=int(LON.size),
              lat=[float(x) for x in LAT], lon=[float(x) for x in LON], months=MONTHS,
              gases=dict(xco2=dict(offset=30000, scale=100, unit="ppm", name_ar="ثاني أكسيد الكربون", name_en="Carbon dioxide"),
                         xch4=dict(offset=15000, scale=10, unit="ppb", name_ar="الميثان", name_en="Methane"))),
    xco2=enc_u16(DATA["xco2"]["v"] * 1e6, 30000, 100),
    xch4=enc_u16(DATA["xch4"]["v"] * 1e9, 15000, 10),
    nco2=enc_u8(DATA["xco2"]["nobs"]),
    nch4=enc_u8(DATA["xch4"]["nobs"]),
)
with open(os.path.join(OUT, "embedded.json"), "w") as f:
    json.dump(emb, f, separators=(",", ":"))
with open(os.path.join(OUT, "facts.json"), "w") as f:
    json.dump(facts, f, separators=(",", ":"))

print("embedded bytes:", os.path.getsize(os.path.join(OUT, "embedded.json")))
print("facts bytes:", os.path.getsize(os.path.join(OUT, "facts.json")))
print("global xco2 annual:", {k: round(v["mean"], 2) for k, v in glob["xco2"]["annual"].items()})
print("global xco2 trend:", glob["xco2"]["trend"]["slope_yr"], "r2", glob["xco2"]["trend"]["r2"])
print("global xch4 annual:", {k: round(v["mean"], 2) for k, v in glob["xch4"]["annual"].items()})
print("global xch4 trend:", glob["xch4"]["trend"]["slope_yr"])
print("egypt:", {g: (regions["EGY"][g]["mean"], regions["EGY"][g]["trend"]["slope_yr"] if regions["EGY"][g]["trend"] else None) for g in ("xco2", "xch4")})
print("rel:", rel["global_corr_co2_ch4"], rel["spatial_corr_first_month"], rel["spatial_corr_last_month"], rel["grad"])
print("quality xco2 months min/max:", quality["xco2"]["per_month_min"], quality["xco2"]["per_month_max"])
print("polar absent xco2:", quality["xco2"]["polar_rows_absent"])
