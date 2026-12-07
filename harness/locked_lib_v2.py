"""Logic used by final/run_locked_once_v2.py (Block 4b). Version 2 of harness/locked_lib.py, which is unchanged.
Nothing in this file is executed on LOCKED except through final/run_locked_once_v2.py.

Kept from locked_lib.py: load_method, fit_predict_score (same fit / predict / score), the FREEZE.md hash check,
the go conditions (HUMAN_GO.txt present, LOCKED_DONE.txt absent).

Added in v2:
 a. per-crown predictions (predictions_frame): treeID, variant, method, role, predicted_class, true_class,
    true_change_pct, epoch1_returns (epoch1 returns >= 1.3 m in the crown, scorer.crown_info), covered;
 b. verify_harness_hashes: every file listed in final/FREEZE_HARNESS.md (harness code, the scripts the loader imports,
    config_v2.ini, final/run_locked_once_v2.py and final/FREEZE.md itself) must match its SHA-256;
    verify_loaded_modules: every module loaded from inside 05_PlanA must be a file listed in FREEZE.md or
    FREEZE_HARNESS.md, so a shadowing copy cannot be the one that runs;
 c. verify_identical: harness/method.py and harness/baselines.py byte-identical to the frozen import copies;
 d. run_all / build_outputs compute everything in memory and print nothing; the caller writes, then prints;
 e. package_versions() for the summary json;
 f. the low-level loaders (_load_pair_any, _load_truth_any, nuisance_any) and locked_window() call assert_go
    themselves for any window whose role is not DEV, so no helper loads LOCKED without HUMAN_GO.
Key files (key_v4/truth.csv, key_v3/nuisance.csv) are read line by line and only lines of the requested window are
kept (_window_csv); the harness loader reads them whole. For DEV the result is identical (tested on DEV).
"""
from __future__ import annotations

import hashlib
import importlib.metadata as md
import importlib.util
import io
import json
import platform
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import geopandas as gpd

import loader as L
import scorer as S

VERSION = "v4"
ROOT = L.ROOT.resolve()
FINAL = ROOT / "final"
TRUTH_COLS = ["treeID", "variant", "true_class", "true_change_pct", "dev_fold"]
METHOD_KEYS = ["B0", "B1", "B2", "B2+", "B3", "B4", "PRIMARY", "SECONDARY"]
LABEL = {"PRIMARY": "method_frozen (PRIMARY)", "SECONDARY": "method_secondary_frozen (SECONDARY)"}
FROZEN_REQUIRED = ("method_frozen.py", "method_secondary_frozen.py")
HARNESS_REQUIRED = ("harness/loader.py", "harness/scorer.py", "harness/locked_lib_v2.py", "harness/b2plus.py",
                    "harness/baselines.py", "harness/method.py", "final/run_locked_once_v2.py",
                    "scripts/planA_config.py", "scripts/crown_p95.py", "scripts/nuisance_v3.py", "scripts/noise_v4.py",
                    "config_v2.ini", "final/FREEZE.md")
IDENTICAL = (("harness/method.py", "final/primary_imports/method.py"),
             ("harness/method.py", "final/secondary_imports/method.py"),
             ("harness/baselines.py", "final/secondary_imports/baselines.py"))
PACKAGES = ("numpy", "scipy", "pandas", "scikit-learn", "laspy", "lazrs", "geopandas", "rasterio", "pyogrio",
            "shapely", "pyproj", "joblib", "threadpoolctl")


# ---------------------------------------------------------------- hashes
def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def freeze_table(final_dir=FINAL):
    """{relative file under final/: sha256} from the table in FREEZE.md (same parser as locked_lib.py)."""
    out = {}
    for line in (Path(final_dir) / "FREEZE.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*(PRIMARY|SECONDARY)\s*\|\s*([^|]+?)\s*\|.*\|\s*([0-9a-f]{64})\s*\|\s*$", line)
        if m:
            out[m[2]] = m[3]
    return out


def verify_hashes(final_dir=FINAL):
    """FREEZE.md check, as locked_lib.verify_hashes."""
    final_dir = Path(final_dir)
    tab = freeze_table(final_dir)
    for req in FROZEN_REQUIRED:
        if req not in tab:
            raise SystemExit(f"FREEZE.md lists no SHA-256 for {req}; refusing")
    bad = {f: (h, sha256(final_dir / f)) for f, h in tab.items() if sha256(final_dir / f) != h}
    if bad:
        raise SystemExit(f"SHA-256 mismatch, refusing: {bad}")
    return tab


def harness_table(final_dir=FINAL):
    """{path relative to 05_PlanA: sha256} from the table in FREEZE_HARNESS.md."""
    p = Path(final_dir) / "FREEZE_HARNESS.md"
    if not p.exists():
        raise SystemExit("final/FREEZE_HARNESS.md does not exist; refusing")
    out = {}
    for line in p.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*`?([A-Za-z0-9_./-]+)`?\s*\|\s*([0-9a-f]{64})\s*\|\s*$", line)
        if m:
            out[m[1]] = m[2]
    return out


def verify_harness_hashes(final_dir=FINAL, root=None):
    """Every file in FREEZE_HARNESS.md matches; every HARNESS_REQUIRED file is listed."""
    final_dir = Path(final_dir); root = Path(root) if root is not None else final_dir.parent
    tab = harness_table(final_dir)
    missing = [r for r in HARNESS_REQUIRED if r not in tab]
    if missing:
        raise SystemExit(f"FREEZE_HARNESS.md lists no SHA-256 for {missing}; refusing")
    bad = {f: (h, sha256(root / f)) for f, h in tab.items() if sha256(root / f) != h}
    if bad:
        raise SystemExit(f"harness SHA-256 mismatch, refusing: {bad}")
    return tab


def verify_identical(root=ROOT):
    """harness/method.py and harness/baselines.py are byte-identical to the frozen import copies."""
    root = Path(root)
    bad = [(a, b) for a, b in IDENTICAL if (root / a).read_bytes() != (root / b).read_bytes()]
    if bad:
        raise SystemExit(f"harness file differs from its frozen copy, refusing: {bad}")
    return [f"{a} == {b}" for a, b in IDENTICAL]


def verify_loaded_modules(final_dir=FINAL, extra_allowed=()):
    """Every module in sys.modules whose file lies inside 05_PlanA must be listed (FREEZE.md or FREEZE_HARNESS.md)
    and match its hash now. Returns {module: relative path}."""
    final_dir = Path(final_dir)
    allowed = {f"final/{k}": h for k, h in freeze_table(final_dir).items()}
    allowed.update(harness_table(final_dir))
    out, bad = {}, {}
    for name, mod in list(sys.modules.items()):
        f = getattr(mod, "__file__", None)
        if not f:
            continue
        try:
            rel = Path(f).resolve().relative_to(ROOT).as_posix()
        except ValueError:
            continue                      # outside 05_PlanA (site-packages, stdlib)
        out[name] = rel
        if rel in extra_allowed:
            continue
        if rel not in allowed:
            bad[name] = (rel, "not listed in FREEZE.md or FREEZE_HARNESS.md")
        elif sha256(ROOT / rel) != allowed[rel]:
            bad[name] = (rel, "hash differs")
    if bad:
        raise SystemExit(f"unverified module loaded, refusing: {bad}")
    return out


def verify_all(final_dir=FINAL, extra_allowed=()):
    final_dir = Path(final_dir)
    return {"freeze": verify_hashes(final_dir), "freeze_harness": verify_harness_hashes(final_dir),
            "identical": verify_identical(final_dir.parent),
            "modules": verify_loaded_modules(final_dir, extra_allowed)}


def assert_go(final_dir=FINAL):
    """The go conditions: HUMAN_GO.txt present, LOCKED_DONE.txt absent, every hash check passes."""
    final_dir = Path(final_dir)
    if not (final_dir / "HUMAN_GO.txt").exists():
        raise SystemExit("final/HUMAN_GO.txt does not exist; refusing to run")
    if (final_dir / "LOCKED_DONE.txt").exists():
        raise SystemExit("final/LOCKED_DONE.txt exists; LOCKED has already been scored; refusing to run again")
    verify_all(final_dir)


# ---------------------------------------------------------------- methods (as locked_lib.load_method)
def _load_file(name, path, extra_path):
    sys.path.insert(0, str(extra_path))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_method(key, final_dir=FINAL):
    final_dir = Path(final_dir)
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


# ---------------------------------------------------------------- data (guarded at the lowest level)
def _role(window):
    return L.window_info(window, VERSION)["role"]


def _guard(window, final_dir=FINAL):
    """Any window that is not DEV needs the full go conditions, checked here inside every loader."""
    if _role(window) != "DEV":
        assert_go(final_dir)


def _window_csv(path, window):
    """DataFrame of the header plus the lines whose first field is `window`; other lines are dropped unparsed."""
    keep = []
    with open(path, "r", encoding="utf-8", newline="") as f:
        keep.append(f.readline())
        if keep[0].split(",", 1)[0].strip() != "window_id":
            raise ValueError(f"{path}: first column is not window_id")
        for line in f:
            if line.split(",", 1)[0] == window:
                keep.append(line)
    return pd.read_csv(io.StringIO("".join(keep)))


def nuisance_any(window, final_dir=FINAL):
    """{treeID: u} for one window (as loader.nuisance), reading only that window's lines."""
    _guard(window, final_dir)
    n = _window_csv(L.KEY_V3 / "nuisance.csv", window)
    n = n[n["window_id"] == window]
    return dict(zip(n["treeID"].astype(int), n["u"].astype(float)))


def _load_pair_any(window, variant, final_dir=FINAL):
    """loader.load_pair(window, variant, "v4"), same code and order, guarded for non-DEV windows."""
    _guard(window, final_dir)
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
    umap = nuisance_any(window, final_dir)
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


def _load_truth_any(window, variant, final_dir=FINAL):
    """loader.load_truth(window, variant, "v4"), guarded; dev_fold is 0 where it is empty."""
    _guard(window, final_dir)
    t = _window_csv(L.KEY_V4 / "truth.csv", window)
    t = t[(t["window_id"] == window) & (t["variant"] == variant)]
    t = t.rename(columns={"crown_id": "treeID"}).reset_index(drop=True)
    t["dev_fold"] = t["dev_fold"].fillna(0).astype(int)
    return t


def locked_window(final_dir=FINAL):
    """Name of the LOCKED window (config only), behind the go conditions."""
    assert_go(final_dir)
    c = L.cfg(VERSION)
    ws = [s.split(":", 1)[1] for s in c.sections() if s.startswith("window:") and c[s].get("role") == "LOCKED"]
    if len(ws) != 1:
        raise RuntimeError(f"expected one LOCKED window, got {ws}")
    return ws[0]


# ---------------------------------------------------------------- scoring (no printing anywhere below)
def fit_predict_score(M, fit_pair, fit_truth, target_pair, target_truth, info):
    """As locked_lib.fit_predict_score; the per-crown frame also carries epoch1_returns and covered."""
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
    res["info"] = info
    return res


def role_of(key):
    return key if key in ("PRIMARY", "SECONDARY") else "BASELINE"


def run_all(methods, fit_pairs, fit_truths, target_pairs, target_truths):
    """methods: {key: class}; the others: {variant: ...}. Returns [(key, variant, res)]. Prints nothing."""
    out = []
    infos = {v: S.crown_info(target_pairs[v]) for v in target_pairs}
    for v in target_pairs:
        for key, M in methods.items():
            out.append((key, v, fit_predict_score(M, fit_pairs[v], fit_truths[v], target_pairs[v],
                                                  target_truths[v], infos[v])))
    return out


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


def predictions_frame(label, role, variant, res):
    d = res["all"]["pred"]
    info = res["info"]
    return pd.DataFrame({"treeID": d["treeID"].astype(int).to_numpy(), "variant": variant, "method": label,
                         "role": role, "predicted_class": d["pred"].to_numpy(), "true_class": d["true_class"].to_numpy(),
                         "true_change_pct": d["true_change_pct"].to_numpy(),
                         "epoch1_returns": info.loc[d["treeID"].astype(int), "n_epoch1"].astype(int).to_numpy(),
                         "covered": info.loc[d["treeID"].astype(int), "covered"].astype(bool).to_numpy()})


def build_outputs(results):
    """(table DataFrame, predictions DataFrame, scores dict) from run_all output."""
    rows, preds, scores = [], [], {}
    for key, v, res in results:
        label, role = LABEL.get(key, key), role_of(key)
        rows += rows_for(label, role, v, res)
        preds.append(predictions_frame(label, role, v, res))
        scores[f"{label}/{v}"] = {"role": role, "primary_all": res["all"]["primary"],
                                  "primary_covered": res["covered"]["primary"], "params": res["params"]}
    return pd.DataFrame(rows), pd.concat(preds, ignore_index=True), scores


def package_versions():
    out = {"python": platform.python_version(), "executable": sys.executable}
    for p in PACKAGES:
        try:
            out[p] = md.version(p)
        except md.PackageNotFoundError:
            out[p] = None
    return out


def write_outputs(table, preds, summary, table_path, preds_path, summary_path):
    """Writes all three with exclusive creation (never overwrites)."""
    for p in (table_path, preds_path, summary_path):
        if Path(p).exists():
            raise SystemExit(f"{p} exists; refusing to overwrite")
    with open(table_path, "x", newline="", encoding="utf-8") as f:
        table.to_csv(f, index=False)
    with open(preds_path, "x", newline="", encoding="utf-8") as f:
        preds.to_csv(f, index=False)
    with open(summary_path, "x", encoding="utf-8") as f:
        json.dump(summary, f, indent=1, default=str)
