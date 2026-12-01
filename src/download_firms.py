"""Download NASA FIRMS fire detections for the Jan 2025 Palisades + Eaton fires.

Usage:
    export FIRMS_MAP_KEY=your_key      # or put it in .env
    python src/download_firms.py

The FIRMS area API returns at most 5 days per request, so we loop in chunks.
Output: data/firms_la_jan2025.csv (times converted to Pacific).
"""
import os
import sys
from datetime import date, timedelta
from io import StringIO
from pathlib import Path

import pandas as pd
import requests

# Optional: load .env for local runs (pip install python-dotenv)
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

KEY = os.environ.get("FIRMS_MAP_KEY")
if not KEY:
    sys.exit("Set FIRMS_MAP_KEY (env var or GitHub secret). Free key: "
             "https://firms.modaps.eosdis.nasa.gov/api/map_key/")

BBOX = "-118.75,33.95,-117.95,34.30"          # west,south,east,north
SOURCES = ["VIIRS_SNPP_SP", "VIIRS_NOAA20_SP", "MODIS_SP"]  # _SP = final archive
START, END = date(2025, 1, 6), date(2025, 2, 1)
CHUNK = 5                                      # API max days per request
BASE = "https://firms.modaps.eosdis.nasa.gov/api/area/csv"

OUT = Path("data/firms_la_jan2025.csv")


def fetch(source: str, start: date) -> pd.DataFrame:
    url = f"{BASE}/{KEY}/{source}/{BBOX}/{CHUNK}/{start.isoformat()}"
    r = requests.get(url, timeout=60)
    r.raise_for_status()
    text = r.text.strip()
    if not text or not text.lower().startswith("latitude"):
        # FIRMS returns plain-text errors (bad key, no data, etc.)
        print(f"  ! {source} {start}: {text[:120] or 'empty response'}")
        return pd.DataFrame()
    df = pd.read_csv(StringIO(text))
    df["source"] = source
    return df


def main() -> None:
    frames = []
    for source in SOURCES:
        d = START
        while d <= END:
            print(f"{source} {d} ...")
            df = fetch(source, d)
            if not df.empty:
                frames.append(df)
            d += timedelta(days=CHUNK)

    if not frames:
        sys.exit("No data returned. Check your key and the data_availability endpoint.")

    all_df = pd.concat(frames, ignore_index=True)
    all_df = all_df.drop_duplicates(
        subset=["latitude", "longitude", "acq_date", "acq_time", "source"]
    )

    # FIRMS times are UTC (acq_time is HHMM). Convert to Pacific.
    t = all_df["acq_time"].astype(int).astype(str).str.zfill(4)
    utc = pd.to_datetime(all_df["acq_date"] + " " + t.str[:2] + ":" + t.str[2:],
                         utc=True)
    all_df["time_pt"] = utc.dt.tz_convert("America/Los_Angeles")

    # Rough fire assignment: Palisades is west of ~-118.4, Eaton is east.
    all_df["fire"] = all_df["longitude"].apply(
        lambda x: "Palisades" if x < -118.4 else "Eaton"
    )

    OUT.parent.mkdir(exist_ok=True)
    all_df.to_csv(OUT, index=False)
    print(f"Saved {len(all_df)} detections -> {OUT}")


if __name__ == "__main__":
    main()
