"""Gate W4 (= H4 extended): 06_Lab holds no LAZ file, no LOCKED data, no u, and no gps_time, treetop_height, height,
winRadius, z or unscaled hag. Also: lab data equal the version 3 loader output; lab scorer reproduces harness scores.
Run:  run_py.bat -B harness/check_lab.py [v3|v4]   -> results/check_lab_<version>.json (v4: 06_Lab_v4, also no point below 0.5 m)"""
import json
import re
import subprocess
import sys

import numpy as np
import pandas as pd

import loader as L

VERSION = sys.argv[1] if len(sys.argv) > 1 else "v3"
LAB = L.ROOT.parent / ("06_Lab" if VERSION == "v3" else f"06_Lab_{VERSION}")
EP_KEYS = sorted(L.EPOCH_FIELDS)
FORBIDDEN_FIELDS = {"gps_time", "treetop_height", "height", "winRadius", "z", "Z", "u", "nuisance", "point_source_id",
                    "intensity", "area_m2", "inside_window", "low_support_dtm"}
TEXT_TOKENS = r"\b(gps_time|treetop_height|height|winRadius|nuisance|LOCKED|W327600_7280500|327600|7280500)\b"
LOCKED_BYTES = [b"W327600", b"327600", b"7280500", b"LOCKED", b"nuisance"]


def main():
    res = {"files": {}}
    files = sorted(q for q in LAB.rglob("*") if q.is_file())
    res["n_files"] = len(files)
    res["laz_or_las_or_raster_or_gpkg"] = [str(q.relative_to(LAB)) for q in files
                                           if q.suffix.lower() in (".laz", ".las", ".tif", ".gpkg", ".npy", ".pkl", ".npz") and q.parent.name != "data"]
    res["laz_or_las_or_raster_or_gpkg"] += [str(q.relative_to(LAB)) for q in files if q.suffix.lower() in (".laz", ".las", ".tif", ".gpkg", ".npy", ".pkl")]
    w = L.window_info(L.dev_window(VERSION), VERSION); buf = 20.0
    bx = (w["x0"] - buf, w["y0"] - buf, w["x0"] + w["size"] + buf, w["y0"] + w["size"] + buf)
    issues = []
    for q in files:
        rel = str(q.relative_to(LAB)).replace("\\", "/"); info = {}
        raw = q.read_bytes()
        hits = [b.decode() for b in LOCKED_BYTES if b in raw]
        if hits:
            issues.append(f"{rel}: raw bytes contain {hits}")
        if q.suffix == ".npz":
            with np.load(q, allow_pickle=False) as f:
                keys = sorted(f.files); info["keys"] = keys
                if bad := set(keys) & FORBIDDEN_FIELDS:
                    issues.append(f"{rel}: forbidden keys {bad}")
                if "crowns" in q.name:
                    if keys != ["geometry_wkt", "treeID"]:
                        issues.append(f"{rel}: crowns keys {keys}")
                    txt = " ".join(f["geometry_wkt"].tolist())
                    nums = np.array([float(v) for v in re.findall(r"-?\d+\.?\d*", txt)])
                    xs, ys = nums[0::2], nums[1::2]
                    info["vertex_bbox"] = [float(xs.min()), float(ys.min()), float(xs.max()), float(ys.max())]
                    if xs.min() < bx[0] - 50 or xs.max() > bx[2] + 50 or ys.min() < bx[1] - 50 or ys.max() > bx[3] + 50:
                        issues.append(f"{rel}: crown vertices outside DEV area")
                else:
                    if keys != EP_KEYS:
                        issues.append(f"{rel}: epoch keys {keys}")
                    x, y = f["x"], f["y"]
                    info["min_hag"] = float(f["hag"].min())
                    if VERSION == "v4" and f["hag"].min() < 0.5:
                        issues.append(f"{rel}: points below 0.5 m")
                    info["n"] = int(x.size); info["bbox"] = [float(x.min()), float(y.min()), float(x.max()), float(y.max())]
                    if x.min() < bx[0] or x.max() >= bx[2] or y.min() < bx[1] or y.max() >= bx[3]:
                        issues.append(f"{rel}: points outside the DEV buffered window")
        else:
            txt = raw.decode("utf-8")
            toks = sorted(set(re.findall(TEXT_TOKENS, txt)))
            info["forbidden_tokens"] = toks
            if toks:
                issues.append(f"{rel}: text tokens {toks}")
            if q.suffix == ".csv":
                cols = list(pd.read_csv(q, nrows=0).columns); info["columns"] = cols
                if cols != ["treeID", "variant", "true_class", "true_change_pct", "dev_fold"]:
                    issues.append(f"{rel}: columns {cols}")
        res["files"][rel] = info
    # dev_truth = DEV truth v3 exactly
    dt = pd.read_csv(LAB / "dev_truth.csv")
    t3 = L.load_truth(L.dev_window(VERSION), None, VERSION)
    m = dt.merge(t3, on=["treeID", "variant"], suffixes=("", "_k"))
    res["dev_truth"] = {"rows": int(len(dt)), "rows_matched": int(len(m)),
                        "class_equal": bool((m.true_class == m.true_class_k).all()),
                        "pct_equal": bool(np.allclose(m.true_change_pct, m.true_change_pct_k, equal_nan=True)),
                        "folds": sorted(dt.dev_fold.unique().tolist())}
    if len(m) != len(dt) or len(dt) != len(t3) or not res["dev_truth"]["class_equal"]:
        issues.append("dev_truth.csv does not equal DEV truth v3")
    # hag = version 3 loader output, not the unscaled version 2 hag
    wid = L.dev_window(VERSION); umap = L.nuisance(wid)
    hagcheck = {}
    for v in ("DENSITY", "DENSITY_LINE"):
        p3 = L.load_pair(wid, v, VERSION); p2 = L.load_pair(wid, v, "v2")
        if VERSION == "v4":   # align v2 (unscaled) points with the kept v4 points: keep = scaled v3 hag >= 0.5
            p3v3 = L.load_pair(wid, v, "v3")
            for ep in ("epoch1", "epoch2"):
                k = p3v3[ep]["hag"] >= 0.5
                p2[ep] = {kk: vv[k] for kk, vv in p2[ep].items()}
            del p3v3
        for ep in ("epoch1", "epoch2"):
            with np.load(LAB / "data" / f"{v}_{ep}.npz") as f:
                eq_all = all(np.array_equal(f[k], p3[ep][k]) for k in L.EPOCH_FIELDS)
                incrown = f["crown_id"] > 0
                u_pt = np.array([umap.get(int(c), 1.0) for c in np.unique(f["crown_id"][incrown])])
                diff = f["hag"][incrown] != p2[ep]["hag"][incrown]
                nz = p2[ep]["hag"][incrown] != 0
                hagcheck[f"{v}/{ep}"] = {"equal_to_v3_loader": bool(eq_all),
                                         "crown_points": int(incrown.sum()),
                                         "crown_points_nonzero_hag_differing_from_unscaled": float(diff[nz].mean()),
                                         "outside_crown_equal_unscaled": bool(np.array_equal(f["hag"][~incrown], p2[ep]["hag"][~incrown])),
                                         "crowns_u_min_max": [float(u_pt.min()), float(u_pt.max())]}
                if not eq_all:
                    issues.append(f"{v}/{ep}: lab arrays differ from v3 loader")
        del p2, p3
    res["hag_check"] = hagcheck
    # lab scorer reproduces harness v3 scores for B1 / B2
    cmd = [sys.executable, "-B", "run_example.py"] if VERSION == "v3" else [str(LAB / "run_py.bat"), "-B", "run_example.py"]
    r = subprocess.run(cmd, cwd=LAB, capture_output=True, text=True)
    res["run_example_stdout"] = r.stdout; res["run_example_returncode"] = r.returncode
    harness = json.load(open(L.ROOT / "results" / f"baselines_dev_{VERSION}.json"))
    repro = {}
    for line in r.stdout.splitlines():
        mm = re.match(r"(B\d) (\S+): primary ([\d.]+) .* covered-only ([\d.]+)", line)
        if mm:
            k = f"{mm[1]}/{mm[2]}"
            repro[k] = abs(float(mm[3]) - harness[k]["mean"]) < 5e-5 and abs(float(mm[4]) - harness[k]["covered_mean"]) < 5e-5
    res["lab_reproduces_harness"] = repro
    if r.returncode != 0 or len(repro) != 4 or not all(repro.values()):
        issues.append("lab run_example does not reproduce harness scores")
    res["issues"] = issues
    res["W4"] = "PASS" if not issues and not res["laz_or_las_or_raster_or_gpkg"] else "FAIL"
    json.dump(res, open(L.ROOT / "results" / f"check_lab_{VERSION}.json", "w"), indent=1)
    print(json.dumps({k: res[k] for k in ("n_files", "laz_or_las_or_raster_or_gpkg", "dev_truth", "hag_check",
                                          "lab_reproduces_harness", "issues", "W4")}, indent=1))
    print(r.stdout)


if __name__ == "__main__":
    main()
