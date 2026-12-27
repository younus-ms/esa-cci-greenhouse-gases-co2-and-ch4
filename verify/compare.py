"""Independent check: for every printed analysis card, recompute the same figure
straight from the raw NetCDF files (own code path) and compare with the page text."""
import json
import os
import re
import sys

import numpy as np
from scipy.io import netcdf_file

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(ROOT, "build"))
from regions import REGIONS  # region boxes are inputs, not computation

BY_NAME = {}
for r in REGIONS:
    BY_NAME[r["en"]] = r

printed = json.load(open(os.path.join(HERE, "printed.json")))
cards = printed["analyses"]


def load(gas):
    nc = netcdf_file(os.path.join(ROOT, "raw", "xco2_ghgcci_l3_v100_200301_201412.nc" if gas == "xco2"
                                  else "xch4_ghgcci_l3_v100_200301_201412.nc"), "r", mmap=False)
    v = np.array(nc.variables[gas].data, dtype="f8")
    t = np.array(nc.variables["time"].data, dtype="f8")
    lat = np.array(nc.variables["lat"].data, dtype="f8")
    lon = np.array(nc.variables["lon"].data, dtype="f8")
    nc.close()
    v[v >= 1e19] = np.nan
    mon = []
    for d in t:
        day = np.datetime64("1990-01-01") + np.timedelta64(int(round(d * 86400)), "s")
        mon.append(str(day)[:7])
    return v, lat, lon, mon


DATA = {"xco2": load("xco2"), "xch4": load("xch4")}
SCALE = {"xco2": 1e6, "xch4": 1e9}


def series(gas, r):
    v, lat, lon, mon = DATA[gas]
    m = np.zeros((lat.size, lon.size), dtype=bool)
    for a, b, c, d in r["boxes"]:
        m[np.ix_((lat >= a) & (lat < b), (lon >= c) & (lon < d))] = True
    w = np.cos(np.deg2rad(lat))[:, None] * m
    out = np.full(v.shape[0], np.nan)
    for i in range(v.shape[0]):
        ok = np.isfinite(v[i]) & m
        if ok.any():
            out[i] = (v[i][ok] * w[ok]).sum() / w[ok].sum()
    return out * SCALE[gas], mon


def annual_mean(gas, r, year):
    s, mon = series(gas, r)
    sel = np.array([m.startswith(str(year)) for m in mon]) & np.isfinite(s)
    return float(s[sel].mean()) if sel.any() else None


def trend(gas, r):
    s, mon = series(gas, r)
    ok = np.isfinite(s)
    if ok.sum() < 24:
        return None
    y = s[ok]
    mo = np.array([int(m[5:7]) for m in mon])[ok]
    yr = np.array([int(m[:4]) + (int(m[5:7]) - 0.5) / 12 for m in mon])[ok]
    clim = np.array([y[mo == k].mean() for k in range(1, 13)])
    a = y - clim[mo - 1]
    xm = yr.mean(); am = a.mean()
    return float(((yr - xm) * (a - am)).sum() / ((yr - xm) ** 2).sum())


def amplitude(gas, r):
    s, mon = series(gas, r)
    ok = np.isfinite(s)
    y = s[ok]; mo = np.array([int(m[5:7]) for m in mon])[ok]
    clim = [y[mo == k].mean() for k in range(1, 13)]
    return float(max(clim) - min(clim))


NUM = re.compile(r"[-−+]?\d[\d,]*(?:\.\d+)?")


def nums(text):
    out = []
    for m in NUM.findall(text.replace("\u2212", "-")):
        try:
            out.append(float(m.replace(",", "")))
        except ValueError:
            pass
    return out


def gas_of(text):
    if "carbon dioxide" in text:
        return "xco2"
    if "methane" in text:
        return "xch4"
    return None


def place_of(text):
    m = re.search(r"Place: ([^·]+?)(?: \(| ·|$)", text)
    return m.group(1).strip() if m else None


results = []
for c in cards:
    blob = c["title"] + " || " + c["fig"]
    gas = gas_of(blob)
    place = place_of(c["fig"])
    if not gas or not place or place not in BY_NAME:
        continue
    r = BY_NAME[place]
    numbers = nums(c["fig"] + " " + c["formula"] + " " + c["concl"])
    exp = None
    kind = None
    if "Annual mean" in c["title"]:
        m = re.search(r"Year: (\d{4})", c["fig"])
        if m:
            exp = annual_mean(gas, r, int(m.group(1)))
            kind = "annual"
    elif "Linear trend" in c["title"]:
        exp = trend(gas, r)
        kind = "trend"
    elif "Seasonal cycle" in c["title"]:
        exp = amplitude(gas, r)
        kind = "amplitude"
    if exp is None or not numbers:
        continue
    tol = 0.06 if kind != "trend" else 0.006
    hit = [v for v in numbers if abs(v - exp) <= max(tol, abs(exp) * 0.0008)]
    results.append(dict(card=c["id"], kind=kind, gas=gas, place=place, expected=exp, printed_hit=bool(hit), title=c["title"][:70]))

# global checks that do not follow the per-card pattern
EXP = json.load(open(os.path.join(HERE, "expected.json")))
kpis = printed.get("overviewKpis", [])
ok_kpi = any(abs(v - EXP["xco2_global_month_2014-12"]) <= 0.06 for k in kpis for v in nums(k))
results.append(dict(card="kpi", kind="kpi", gas="xco2", place="GLOBE",
                    expected=EXP["xco2_global_month_2014-12"], printed_hit=ok_kpi, title="overview KPI 2014-12"))

passed = sum(1 for r in results if r["printed_hit"])
print(f"checks: {len(results)}  passed: {passed}  failed: {len(results) - passed}")
for r in results:
    if not r["printed_hit"]:
        print("  FAIL", r["card"], r["kind"], r["place"], "expected", round(r["expected"], 3), "|", r["title"])
json.dump(results, open(os.path.join(HERE, "compare.json"), "w"), indent=1)
sys.exit(0 if passed == len(results) else 1)
