"""G6: a fresh Python process started in 05_PlanA loads one pair and the truth table using config.ini only.
Run from the 05_PlanA folder:  python scripts/load_test.py
Uses only configparser + the paths in ./config.ini (no import of the build modules)."""
import configparser
import csv
from pathlib import Path

import laspy

cfg = configparser.ConfigParser()
if not cfg.read("config.ini", encoding="utf-8"):
    raise SystemExit("config.ini not found in the current folder; start this from 05_PlanA")
bench = Path(cfg["paths"]["benchmark"]); key = Path(cfg["paths"]["key"])
split = list(csv.DictReader(open(key / "split.csv")))
wid = split[0]["window_id"]
variant = cfg["params"]["variants"].split(",")[0].strip()
pair = bench / wid / variant
e1 = laspy.read(pair / "epoch1.laz"); e2 = laspy.read(pair / "epoch2.laz")
truth = list(csv.DictReader(open(key / "truth.csv")))
rows = [r for r in truth if r["window_id"] == wid and r["variant"] == variant]
print(f"pair {pair.as_posix()}: epoch1 {len(e1.points)} points, epoch2 {len(e2.points)} points; "
      f"crowns.gpkg {(pair / 'crowns.gpkg').exists()}, dtm.tif {(pair / 'dtm.tif').exists()}")
print(f"truth.csv: {len(truth)} rows; {len(rows)} for {wid}/{variant}")
print("G6 OK" if len(e1.points) and len(e2.points) and rows else "G6 FAIL")
