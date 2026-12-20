"""
Build synthetic hourly demand for the NTDC system (2025) from public NASA
POWER weather data.

Two loads are produced:
  Load       national NTDC demand, scaled to an illustrative 25,000 MW peak
  KE Export  power exported to K-Electric, as an illustrative share of a
             synthetic Karachi profile, capped at the 2,050 MW interconnection

Both are ILLUSTRATIVE and do not reproduce NTDC or K-Electric measured data.

Usage:
    python scripts/build_demand.py            # download weather + build demand
    python scripts/build_demand.py --offline  # rebuild from data/weather/
"""

import argparse
import json
import pathlib
import urllib.request

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[1]
WEATHER = ROOT / "data" / "weather"
OUTPUT = ROOT / "data" / "demand_2025_synthetic.csv"

PEAK_MW = 25_000
KE_SHARE, KE_CAP = 0.40, 2_050

# load centre: (latitude, longitude, share of NTDC demand)
SITES = {
    "lahore": (31.55, 74.35, 0.35),
    "faisalabad": (31.42, 73.08, 0.20),
    "multan": (30.20, 71.47, 0.20),
    "peshawar": (34.01, 71.58, 0.15),
    "hyderabad": (25.40, 68.37, 0.10),
}
KARACHI = (24.86, 67.01)

HOUR_SHAPE = np.array([
    0.88, 0.85, 0.82, 0.80, 0.78, 0.78, 0.80, 0.83,
    0.86, 0.88, 0.90, 0.91, 0.91, 0.91, 0.91, 0.92,
    0.93, 0.95, 0.98, 1.00, 1.00, 0.99, 0.96, 0.92,
])


def fetch(name, lat, lon, offline):
    path = WEATHER / f"{name}_2025.csv"
    if offline:
        return pd.read_csv(path, index_col=0, parse_dates=True)
    url = (
        "https://power.larc.nasa.gov/api/temporal/hourly/point?parameters=T2M,RH2M&community=RE"
        f"&latitude={lat}&longitude={lon}&start=20250101&end=20251231&format=JSON&time-standard=LST"
    )
    with urllib.request.urlopen(url, timeout=120) as response:
        df = pd.DataFrame(json.load(response)["properties"]["parameter"])
    df.index = pd.to_datetime(df.index, format="%Y%m%d%H")
    df.index.name = "snapshot"
    df = df.replace(-999.0, np.nan).interpolate(limit_direction="both")
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path)
    return df


def profile(temp, heating=0.010):
    """Temperature-driven demand shape: lagged cooling, light heating, weekday effect."""
    felt = temp.rolling(6, min_periods=1).mean().shift(3).bfill()
    idx = temp.index
    cooling = 0.040 * np.clip(felt - 22, 0, None)
    heat = heating * np.clip(14 - felt, 0, None)
    weekday = np.where(idx.dayofweek == 6, 0.93, np.where(idx.dayofweek == 4, 0.97, 1.0))
    raw = pd.Series(HOUR_SHAPE[idx.hour] * (1 + cooling + heat) * weekday, index=idx)
    return raw.rolling(3, center=True, min_periods=1).mean()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()

    temp = sum(share * fetch(n, la, lo, args.offline)["T2M"] for n, (la, lo, share) in SITES.items())
    national = profile(temp)
    national = national / national.max() * PEAK_MW

    karachi = fetch("karachi", *KARACHI, args.offline)
    ke = profile(karachi["T2M"] + 0.05 * (karachi["RH2M"] - 50).clip(lower=0), heating=0)
    ke_export = (ke / ke.max() * 3_800 * KE_SHARE).clip(upper=KE_CAP)

    out = pd.DataFrame({"Load": national, "KE Export": ke_export}).round(2)
    out.index.name = "snapshot"
    out.to_csv(OUTPUT)
    print(out.describe().round(0))
    print(f"Annual NTDC demand: {out['Load'].sum() / 1e6:.1f} TWh, KE export: {out['KE Export'].sum() / 1e6:.1f} TWh")


if __name__ == "__main__":
    main()
