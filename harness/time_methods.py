"""Block 6 Part B: wall-clock fit and predict time on DEV DENSITY for B2+, B5+, PRIMARY and SECONDARY.
One run each, one fresh process each, same machine. Data loading is NOT timed. fit = m.fit([pair], truth of all DEV
DENSITY crowns); predict = m.predict(pair) on the same pair (all 1951 crowns), right after fit. Timer:
time.perf_counter. Note: B5+, PRIMARY and SECONDARY cache per-pair work by id(pair) during fit, so predict reuses it.
Nothing is scored. The frozen methods are only imported and timed (final/method_frozen.py, method_secondary_frozen.py,
read via rescore_dev_final.make as in Block 4a).
Run:  harness\\run_py.bat -B harness\\time_methods.py all      -> logs/block6/timing.json"""
import json
import platform
import subprocess
import sys
import time
from pathlib import Path

HARNESS = Path(__file__).resolve().parent
ROOT = HARNESS.parent
KEYS = ["B2+", "B5+", "PRIMARY", "SECONDARY"]
OUT = ROOT / "logs" / "block6" / "timing.json"


def one(key):
    sys.path.insert(0, str(HARNESS))
    if key == "B5+":
        from b5plus import B5Plus as M
    else:
        import rescore_dev_final as R
        M, _ = R.make(key)
    import loader as L
    import locked_lib_v2 as K
    dev = L.dev_window("v4")
    pair = K._load_pair_any(dev, "DENSITY")
    truth = K._load_truth_any(dev, "DENSITY")[K.TRUTH_COLS]
    started = time.strftime("%Y-%m-%d %H:%M:%S %z")
    t0 = time.perf_counter(); m = M(); m.fit([pair], truth.copy()); t1 = time.perf_counter()
    pred = m.predict(pair); t2 = time.perf_counter()
    print(json.dumps({"key": key, "started": started, "fit_s": t1 - t0, "predict_s": t2 - t1, "total_s": t2 - t0,
                      "n_predicted": len(pred), "n_points_epoch1": int(len(pair["epoch1"]["hag"])),
                      "n_points_epoch2": int(len(pair["epoch2"]["hag"]))}), flush=True)


def driver():
    if OUT.exists():
        raise SystemExit("exists")
    res = {"machine": platform.platform(), "processor": platform.processor(), "python": platform.python_version(), "runs": []}
    for key in KEYS:
        r = subprocess.run([sys.executable, "-B", str(Path(__file__)), "one", key], cwd=str(HARNESS),
                           capture_output=True, text=True)
        if r.returncode != 0:
            print(r.stderr[-2000:]); raise SystemExit(f"{key} failed")
        line = [l for l in r.stdout.splitlines() if l.startswith("{")][-1]
        res["runs"].append(json.loads(line)); print(line, flush=True)
    with open(OUT, "x") as f:
        json.dump(res, f, indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "one":
        one(sys.argv[2])
    else:
        driver()
