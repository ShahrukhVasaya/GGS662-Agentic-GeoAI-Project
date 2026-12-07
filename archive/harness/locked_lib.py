"""Logic used by final/run_locked_once.py: fit on DEV only, predict a target window, score it.
Nothing in this file is executed on LOCKED except through final/run_locked_once.py.

- load_method(key): B0 B1 B2 B2+ B3 B4 (harness) or PRIMARY / SECONDARY (the frozen files, imported from final/).
- fit_predict_score(M, fit_pair, fit_truth, target_pair, target_truth, info): one fit on the fit truth, one prediction
  on the target pair, the primary score on all target crowns and on covered target crowns, and the scorer's
  breakdown rows (scorer.breakdown_rows, the same tables as the DEV re-score).
- _load_pair_any / _load_truth_any: the harness loader's version-4 code (loader.load_pair, loader.load_truth) without
  its DEV-only role check. They are called on DEV by harness/test_locked_logic_dev.py, which checks that they return
  exactly what loader.load_pair / loader.load_truth return. On LOCKED they are reached only through load_locked_pair /
  load_locked_truth, which re-check the go conditions (assert_go) first.
"""
from __future__ import annotations

import hashlib
import importlib.util
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd

import loader as L
import scorer as S

VERSION = "v4"
ROOT = L.ROOT
FINAL = ROOT / "final"
TRUTH_COLS = ["treeID", "variant", "true_class", "true_change_pct", "dev_fold"]
METHOD_KEYS = ["B0", "B1", "B2", "B2+", "B3", "B4", "PRIMARY", "SECONDARY"]
LABEL = {"PRIMARY": "method_frozen (PRIMARY)", "SECONDARY": "method_secondary_frozen (SECONDARY)"}
FROZEN_REQUIRED = ("method_frozen.py", "method_secondary_frozen.py")


# ---------------------------------------------------------------- guards
def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def freeze_table(final_dir=FINAL):
    """{relative file under final/: sha256} from the table in FREEZE.md."""
    out = {}
    for line in (final_dir / "FREEZE.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(PRIMARY|SECONDARY)\s*\|\s*([^|]+?)\s*\|.*\|\s*([0-9a-f]{64})\s*\|\s*$", line)
        if m:
            out[m[2]] = m[3]
    return out


def verify_hashes(final_dir=FINAL):
    """Raises SystemExit unless every file listed in FREEZE.md (both frozen methods and their imports) matches."""
    tab = freeze_table(final_dir)
    for req in FROZEN_REQUIRED:
        if req not in tab:
            raise SystemExit(f"FREEZE.md lists no SHA-256 for {req}; refusing")
    bad = {f: (h, sha256(final_dir / f)) for f, h in tab.items() if sha256(final_dir / f) != h}
    if bad:
        raise SystemExit(f"SHA-256 mismatch, refusing: {bad}")
    return tab


def assert_go(final_dir=FINAL):
    """The go conditions: HUMAN_GO.txt present, LOCKED_DONE.txt absent, hashes match FREEZE.md."""
    if not (final_dir / "HUMAN_GO.txt").exists():
        raise SystemExit("final/HUMAN_GO.txt does not exist; refusing to run")
    if (final_dir / "LOCKED_DONE.txt").exists():
        raise SystemExit("final/LOCKED_DONE.txt exists; LOCKED has already been scored; refusing to run again")
    verify_hashes(final_dir)


# ---------------------------------------------------------------- methods
def _load_file(name, path, extra_path):
    sys.path.insert(0, str(extra_path))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_method(key, final_dir=FINAL):
    if key == "PRIMARY":
        return _load_file("method_frozen", final_dir / "method_frozen.py", final_dir / "primary_imports").Idea04
    if key == "SECONDARY":
        return _load_file("method_secondary_frozen", final_dir / "method_secondary_frozen.py",
                          final_dir / "secondary_imports").Idea
    if key == "B2+":
        from b2plus import B2Plus
        return B2Plus
    from baselines import METHODS_V3
    return METHODS_V3[key]


# ---------------------------------------------------------------- data (loader.load_pair / load_truth, any window)
def _load_pair_any(window, variant):
    """loader.load_pair(window, variant, "v4") without the DEV-only role check (same code, same order)."""
    version = VERSION
    w = L.window_info(window, version)
    d = L.pair_dir(window, variant, version)
    buf = float(L.cfg(version)["params"]["buffer_m"])
    x0, y0, s = w["x0"], w["y0"], w["size"]
    bbox = (x0 - buf, y0 - buf, x0 + s + buf, y0 + s + buf)
    g = gpd.read_file(d / "crowns.gpkg", layer="crowns")
    g = g[["treeID", "geometry"]].copy()
    g["treeID"] = g["treeID"].astype("int64")
    crowns = g.sort_values("treeID").reset_index(drop=True)
    lab, tr = L.CP.label_grid(crowns)
    umap = L.nuisance(window)
    out = {"window": window, "variant": variant}
    for ep in ("epoch1", "epoch2"):
        pts = L.CP.read_points([str(d / f"{ep}.laz")], bbox, fields=("return_number", "number_of_returns"))
        hag = L.CP.normalise(pts["x"], pts["y"], pts["z"], str(d / "dtm.tif"), pts["z_scale"])
        cid = L.CP.assign(pts["x"], pts["y"], lab, tr).astype("int64")
        hag = L.scale_hag(hag, cid, umap, pts["z_scale"])
        keep, hag = L.apply_v4(hag, window, variant, ep)
        out[ep] = {"x": pts["x"][keep].astype("float64"), "y": pts["y"][keep].astype("float64"),
                   "hag": hag.astype("float64"), "return_number": pts["return_number"][keep].astype("uint8"),
                   "number_of_returns": pts["number_of_returns"][keep].astype("uint8"), "crown_id": cid[keep]}
    out["crowns"] = crowns
    return out


def _load_truth_any(window, variant):
    """loader.load_truth(window, variant, "v4") without the DEV-only role check; dev_fold is 0 where it is empty."""
    t = pd.read_csv(L.KEY_V4 / "truth.csv")
    t = t[(t["window_id"] == window) & (t["variant"] == variant)]
    t = t.rename(columns={"crown_id": "treeID"}).reset_index(drop=True)
    t["dev_fold"] = t["dev_fold"].fillna(0).astype(int)
    return t


def locked_window():
    c = L.cfg(VERSION)
    ws = [s.split(":", 1)[1] for s in c.sections() if s.startswith("window:") and c[s].get("role") == "LOCKED"]
    if len(ws) != 1:
        raise RuntimeError(f"expected one LOCKED window, got {ws}")
    return ws[0]


def load_locked_pair(variant, final_dir=FINAL):
    assert_go(final_dir)
    return _load_pair_any(locked_window(), variant)


def load_locked_truth(variant, final_dir=FINAL):
    assert_go(final_dir)
    return _load_truth_any(locked_window(), variant)


# ---------------------------------------------------------------- scoring
def fit_predict_score(M, fit_pair, fit_truth, target_pair, target_truth, info):
    """Fit once on fit_truth (crowns of fit_pair), predict every crown of target_pair, score target_truth crowns."""
    m = M()
    m.fit([fit_pair], fit_truth[TRUTH_COLS].copy())
    ids = target_pair["crowns"]["treeID"].astype(int).to_numpy()
    pred = S._check_pred(m.predict(target_pair), ids)
    t = target_truth[TRUTH_COLS]
    covered = set(info.index[info["covered"]])
    res = {"params": {a: getattr(m, a) for a in ("loss_thr", "growth_thr", "train_score") if hasattr(m, a)}}
    for sub, tt in (("all", t), ("covered", t[t["treeID"].isin(covered)])):
        yp = pred.loc[tt["treeID"]].to_numpy()
        df = pd.DataFrame({"treeID": tt["treeID"].to_numpy(), "true_class": tt["true_class"].to_numpy(),
                           "true_change_pct": tt["true_change_pct"].to_numpy(), "pred": yp})
        res[sub] = {"primary": S.primary(tt["true_class"].to_numpy(), yp), "pred": df,
                    "breakdown": S.breakdown_rows(df, info)}
    res["coverage"] = float(info["covered"].mean())
    res["n_covered"] = int(info["covered"].sum())
    res["n_crowns"] = int(len(info))
    return res


def rows_for(label, role, variant, res):
    rows = []
    for sub in ("all", "covered"):
        rows.append(dict(method=label, role=role, variant=variant, subset=sub, metric="primary", group="all",
                         **{"class": "mean3"}, hits=np.nan, n=len(res[sub]["pred"]), value=res[sub]["primary"]))
        b = res[sub]["breakdown"].copy()
        b.insert(0, "subset", sub); b.insert(0, "variant", variant); b.insert(0, "role", role); b.insert(0, "method", label)
        rows.extend(b.to_dict("records"))
    rows.append(dict(method=label, role=role, variant=variant, subset="all", metric="coverage",
                     group="epoch1>=1 return>=1.3m", **{"class": "-"}, hits=res["n_covered"], n=res["n_crowns"],
                     value=res["coverage"]))
    return rows
