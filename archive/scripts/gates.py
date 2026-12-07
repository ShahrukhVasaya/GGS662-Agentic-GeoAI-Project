"""Gates G1-G6, computed from the files in 05_PlanA (and the source files via config.ini for G1).
Run after `python scripts/hash_inputs.py after`. Writes logs/gates.json and prints a summary. Exit 1 if any gate fails."""
import csv
import json
import subprocess
import sys
import numpy as np
import pandas as pd
import geopandas as gpd
import laspy
import planA_config as C
import crown_p95 as cp
import pilot_lib as L

BENCH = C.p("benchmark"); KEY = C.p("key"); LOGS = C.p("logs")
BUF = float(C.CFG["params"]["buffer_m"])
VARIANTS = [v.strip() for v in C.CFG["params"]["variants"].split(",")]
wins = C.windows()
split = pd.read_csv(KEY / "split.csv")
truth = pd.read_csv(KEY / "truth.csv")
res = {}

# G1: input hashes before == after
h = list(csv.DictReader(open(LOGS / "input_hashes.csv")))
bef = {r["path"]: r["sha256"] for r in h if r["stage"] == "before"}
aft = {r["path"]: r["sha256"] for r in h if r["stage"] == "after"}
g1_changed = [p for p in bef if aft.get(p) != bef[p]]
res["G1"] = dict(pass_=bool(aft) and not g1_changed, n_inputs=len(bef), n_after=len(aft), changed=g1_changed)


def recs(path):
    a = laspy.read(path).points.array
    return np.ascontiguousarray(a), a.dtype.itemsize


# G2: zero identical points between epoch1 and epoch2 (full record bytes; XYZ-only reported too)
g2 = {}
for wid in wins:
    for v in VARIANTS:
        d = BENCH / wid / v
        a, sz = recs(d / "epoch1.laz"); b, _ = recs(d / "epoch2.laz")
        va = a.view(np.dtype((np.void, sz))).ravel(); vb = b.view(np.dtype((np.void, sz))).ravel()
        common = np.intersect1d(va, vb)
        xa = pd.MultiIndex.from_arrays([a["X"], a["Y"], a["Z"]]); xb = pd.MultiIndex.from_arrays([b["X"], b["Y"], b["Z"]])
        n_xyz = int(xa.isin(xb).sum())
        g2[f"{wid}/{v}"] = dict(n_epoch1=len(a), n_epoch2=len(b), identical_records=int(len(common)), shared_xyz_epoch1_points=n_xyz)
res["G2"] = dict(pass_=all(x["identical_records"] == 0 for x in g2.values()), pairs=g2)

# G3: every crown in crowns.gpkg has exactly one row per variant in truth.csv
g3 = {}
for wid in wins:
    for v in VARIANTS:
        ids = set(gpd.read_file(BENCH / wid / v / "crowns.gpkg", layer="crowns")["treeID"].astype(int))
        t = truth[(truth.window_id == wid) & (truth.variant == v)]
        cnt = t["crown_id"].value_counts()
        g3[f"{wid}/{v}"] = dict(crowns_in_gpkg=len(ids), truth_rows=len(t),
                                missing=sorted(ids - set(cnt.index))[:20], duplicated=int((cnt > 1).sum()),
                                extra=sorted(set(cnt.index) - ids)[:20])
    # also: same crown set in every variant of the window
res["G3"] = dict(pass_=all(not x["missing"] and not x["duplicated"] and not x["extra"] and x["crowns_in_gpkg"] == x["truth_rows"]
                           for x in g3.values()), pairs=g3)

# G4: no DEV and LOCKED windows overlap, buffers included (configured boxes and actual epoch-file extents)
boxes = {}
for wid, w in wins.items():
    bb = list(L.bbox_of(w["x0"], w["y0"], w["size"], BUF))
    for v in VARIANTS:
        for ep in ("epoch1", "epoch2"):
            with laspy.open(BENCH / wid / v / f"{ep}.laz") as r:
                hd = r.header
                bb = [min(bb[0], hd.mins[0]), min(bb[1], hd.mins[1]), max(bb[2], hd.maxs[0]), max(bb[3], hd.maxs[1])]
    boxes[wid] = [float(c) for c in bb]
role = dict(zip(split.window_id, split.role))
g4 = []
for a in wins:
    for b in wins:
        if role[a] == "DEV" and role[b] == "LOCKED":
            A, B = boxes[a], boxes[b]
            touch = not (A[2] < B[0] or B[2] < A[0] or A[3] < B[1] or B[3] < A[1])
            g4.append(dict(dev=a, locked=b, dev_box=A, locked_box=B, overlap_or_touch=touch,
                           gap_x=max(B[0] - A[2], A[0] - B[2]), gap_y=max(B[1] - A[3], A[1] - B[3])))
res["G4"] = dict(pass_=bool(g4) and not any(x["overlap_or_touch"] for x in g4), pairs=g4)

# G5: crowns with true_class NONE: full-density P95 before == after (recomputed from key/fulldensity files)
g5 = {}
for wid, w in wins.items():
    d = BENCH / wid / VARIANTS[0]; win = (w["x0"], w["y0"], w["size"])
    pb, _ = cp.run([str(KEY / "fulldensity" / wid / "full_before.laz")], str(d / "crowns.gpkg"), str(d / "dtm.tif"), win, BUF)
    pa, _ = cp.run([str(KEY / "fulldensity" / wid / "full_after.laz")], str(d / "crowns.gpkg"), str(d / "dtm.tif"), win, BUF)
    m = pb.merge(pa, on="treeID", suffixes=("_b", "_a"))
    t = truth[(truth.window_id == wid) & (truth.variant == VARIANTS[0])].set_index("crown_id")
    m["cls"] = t.loc[m.treeID, "true_class"].to_numpy()
    none = m[m.cls == "NONE"]
    same = (none.P95_b.to_numpy() == none.P95_a.to_numpy()) | (none.P95_b.isna() & none.P95_a.isna()).to_numpy()
    # cross-check the truth table's recorded P95 against the recomputation (all crowns)
    tb = t.loc[m.treeID, "p95_full_before_m"].to_numpy(); ta = t.loc[m.treeID, "p95_full_after_m"].to_numpy()
    ok_b = np.isclose(tb, m.P95_b, atol=1e-6, equal_nan=True); ok_a = np.isclose(ta, m.P95_a, atol=1e-6, equal_nan=True)
    g5[wid] = dict(none_crowns=int(len(none)), none_identical=int(same.sum()), none_differ=int((~same).sum()),
                   truth_p95_before_matches=int(ok_b.sum()), truth_p95_after_matches=int(ok_a.sum()), crowns=int(len(m)))
res["G5"] = dict(pass_=all(x["none_differ"] == 0 and x["none_crowns"] > 0 for x in g5.values()), windows=g5)

# G6: fresh process in 05_PlanA, config.ini only
p = subprocess.run([sys.executable, "scripts/load_test.py"], cwd=C.ROOT, capture_output=True, text=True)
res["G6"] = dict(pass_=p.returncode == 0 and "G6 OK" in p.stdout, returncode=p.returncode, stdout=p.stdout.strip(),
                 stderr_tail=p.stderr.strip()[-500:])

(LOGS / "gates.json").write_text(json.dumps(res, indent=1, default=str))
for g, r in res.items():
    print(g, "PASS" if r["pass_"] else "FAIL")
print(json.dumps(res, indent=1, default=str)[:6000])
sys.exit(0 if all(r["pass_"] for r in res.values()) else 1)
