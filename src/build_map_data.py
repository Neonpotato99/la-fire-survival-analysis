"""Turn the FIRMS CSV into a small JSON file the web map reads.

Output: docs/firms_points.json  (list of compact detection records)
"""
import json
from pathlib import Path

import pandas as pd

SRC = Path("data/firms_la_jan2025.csv")
OUT = Path("docs/firms_points.json")

df = pd.read_csv(SRC)
df["time_pt"] = pd.to_datetime(df["time_pt"], utc=True).dt.tz_convert("America/Los_Angeles")
df = df.sort_values("time_pt")

records = [
    {
        "lat": round(r.latitude, 5),
        "lon": round(r.longitude, 5),
        "frp": round(float(r.frp), 1),
        "t": r.time_pt.isoformat(),
        "fire": r.fire,
        "src": r.source,
    }
    for r in df.itertuples()
]

OUT.parent.mkdir(exist_ok=True)
OUT.write_text(json.dumps(records, separators=(",", ":")))
print(f"Wrote {len(records)} points -> {OUT}")
