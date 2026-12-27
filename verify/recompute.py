"""Independent verification.

Part A (this file) recomputes figures straight from the raw NetCDF files with its own
code path (scipy only, no import of the build package) and writes verify/expected.json.
Part B (extract.js) reads what the rendered page prints and writes verify/printed.json.
Part C (compare.py) joins the two.

Usage:  python3 verify/recompute.py && node verify/extract.js && python3 verify/compare.py
"""
import json
import os
import numpy as np
from scipy.io import netcdf_file

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW = os.path.join(ROOT, "raw")
OUT = os.path.join(ROOT, "verify")

# Region boxes are inputs (the same coordinates the app uses), not shared code.
BOXES = {
    "EGY": [[20, 35, 25, 35]],
    "CAIRO": [[30, 35, 30, 35]],
    "ARAB": [[20, 35, 25, 35], [20, 35, 10, 25], [20, 35, -20, 10], [15, 35, 35, 55], [15, 25, 35, 45],
             [10, 25, 40, 55], [0, 15, 40, 55], [0, 15, 30, 40], [-5, 0, 40, 50]],
    "AFRICA": [[-35, 35, -20, 55]],
    "EUROPE": [[35, 70, -10, 40]],
    "GULF": [[25, 30, 45, 60]],
    "GLOBE": [[-90, 90, -180, 180]],
    "C_BEIJING": [[35, 40, 115, 120]],
}


def read(gas):
    nc = netcdf_file(os.path.join(RAW, "xco2_ghgcci_l3_v100_200301_201412.nc" if gas == "xco2"
                                 else "xch4_ghgcci_l3_v100_200301_201412.nc"), "r", mmap=False)
    v = np.array(nc.variables[gas].data, dtype="f8")
    nobs = np.array(nc.variables[gas + "_nobs"].data, dtype="f8")
    t = np.array(nc.variables["time"].data, dtype="f8")
    lat = np.array(nc.variables["lat"].data, dtype="f8")
    lon = np.array(nc.variables["lon"].data, dtype="f8")
    nc.close()
    v[v >= 1e19] = np.nan
    return v, nobs, t, lat, lon


def months(t):
    out = []
    for d in t:
        day = np.datetime64("1990-01-01") + np.timedelta64(int(round(d * 86400)), "s")
        out.append(str(day)[:7])
    return out


def region_mean(v, mask, lat):
    w = np.cos(np.deg2rad(lat))[:, None] * mask
    out = np.full(v.shape[0], np.nan)
    for i in range(v.shape[0]):
        ok = np.isfinite(v[i]) & mask
        if ok.any():
            out[i] = (v[i][ok] * w[ok]).sum() / w[ok].sum()
    return out


def mask_of(lat, lon, boxes):
    m = np.zeros((lat.size, lon.size), dtype=bool)
    for a, b, c, d in boxes:
        m[np.ix_((lat >= a) & (lat < b), (lon >= c) & (lon < d))] = True
    return m


def slope_deseason(series, mons):
    ok = np.isfinite(series)
    if ok.sum() < 24:
        return None
    y = series[ok]
    mo = np.array([int(m[5:7]) for m in mons])[ok]
    yr = np.array([int(m[:4]) + (int(m[5:7]) - 0.5) / 12 for m in mons])[ok]
    clim = np.array([y[mo == k].mean() if (mo == k).any() else np.nan for k in range(1, 13)])
    a = y - clim[mo - 1]
    x = yr
    xm, am = x.mean(), a.mean()
    sxx = ((x - xm) ** 2).sum()
    b = ((x - xm) * (a - am)).sum() / sxx
    resid = a - (am + b * (x - xm))
    r2 = 1 - (resid ** 2).sum() / ((a - am) ** 2).sum()
    return dict(slope=float(b), r2=float(r2), n=int(ok.sum()))


EXPECT = {}
for gas, scale in (("xco2", 1e6), ("xch4", 1e9)):
    v, nobs, t, lat, lon = read(gas)
    mons = months(t)
    x = v * scale
    series = {}
    for rid, boxes in BOXES.items():
        series[rid] = region_mean(x, mask_of(lat, lon, boxes), lat)
    # global mean for a few months
    for mi in (0, 71, 143):
        EXPECT[f"{gas}_global_month_{mons[mi]}"] = float(series["GLOBE"][mi])
    # annual means
    for rid in ("EGY", "ARAB", "AFRICA", "EUROPE", "GLOBE"):
        for yr in (2003, 2010, 2014):
            sel = np.array([m.startswith(str(yr)) for m in mons]) & np.isfinite(series[rid])
            if sel.any():
                EXPECT[f"{gas}_annual_{rid}_{yr}"] = float(series[rid][sel].mean())
    # trends
    for rid in ("EGY", "ARAB", "AFRICA", "GLOBE", "GULF"):
        s = slope_deseason(series[rid], mons)
        if s:
            EXPECT[f"{gas}_trend_{rid}"] = s["slope"]
    # seasonal amplitude
    for rid in ("EGY", "GLOBE", "ARAB"):
        ok = np.isfinite(series[rid])
        y = series[rid][ok]
        mo = np.array([int(m[5:7]) for m in mons])[ok]
        clim = [y[mo == k].mean() for k in range(1, 13) if (mo == k).any()]
        EXPECT[f"{gas}_amp_{rid}"] = float(max(clim) - min(clim))
    # extremes of the global series
    EXPECT[f"{gas}_max_global"] = float(np.nanmax(series["GLOBE"]))
    EXPECT[f"{gas}_min_global"] = float(np.nanmin(series["GLOBE"]))
    # coverage counts
    EXPECT[f"{gas}_valid_cells"] = int(np.isfinite(x).sum())
    EXPECT[f"{gas}_nobs_total"] = int(np.nansum(nobs))
    # year-on-year change of the global annual mean
    ann = {}
    for yr in range(2003, 2015):
        sel = np.array([m.startswith(str(yr)) for m in mons]) & np.isfinite(series["GLOBE"])
        ann[yr] = float(series["GLOBE"][sel].mean())
    EXPECT[f"{gas}_yoy_2010"] = ann[2010] - ann[2009]
    EXPECT[f"{gas}_change_2003_2014"] = ann[2014] - ann[2003]
    # Egypt coverage in months
    EXPECT[f"{gas}_EGY_months"] = int(np.isfinite(series["EGY"]).sum())
    # gap Egypt minus globe in 2014
    EXPECT[f"{gas}_gap_EGY_2014"] = EXPECT[f"{gas}_annual_EGY_2014"] - EXPECT[f"{gas}_annual_GLOBE_2014"]

os.makedirs(OUT, exist_ok=True)
json.dump(EXPECT, open(os.path.join(OUT, "expected.json"), "w"), indent=1)
print("expected figures:", len(EXPECT))
for k in list(EXPECT)[:6]:
    print(" ", k, EXPECT[k])
