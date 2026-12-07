"""Shared helpers for the numbered scripts in reproduce/, the tests in tests/ and notebooks/01_walkthrough_synthetic.

This module imports the frozen code (harness/, final/) and copies none of it. Every setting comes from
reproduce/settings.ini and is exposed here once, as a named constant.

Importing this module only reads settings.ini. It does not change sys.path, load data or write files; the
functions below do that when they are called.

Contents
    settings          RUN_*, BOOT_*, CHECK_*, SYN constants
    paths and data    ROOT, require_data()
    frozen code       use_harness(), load_method(key), harness_classes()
    freeze check      freeze_records(), verify_freeze()
    scoring           primary(), fit_predict(), dev_cross_validate()
    statistics        block_index(), paired_block_bootstrap(), shuffled_label_scores()
    synthetic data    make_synthetic(), run_synthetic_pipeline()
"""
from __future__ import annotations

import configparser
import hashlib
import importlib.util
import re
import sys
from pathlib import Path

import numpy as np

# ----------------------------------------------------------------------------------------------------- settings
ROOT = Path(__file__).resolve().parent.parent
HARNESS = ROOT / "harness"
FINAL = ROOT / "final"
SCRIPTS = ROOT / "scripts"
SETTINGS_FILE = ROOT / "reproduce" / "settings.ini"

DATA_MISSING_EXIT = 3
DATA_MESSAGE = "data not included, see data/README.md"


def _read_settings(path=SETTINGS_FILE):
    c = configparser.ConfigParser(inline_comment_prefixes=None)
    if not c.read(path, encoding="utf-8"):
        raise FileNotFoundError(path)
    return c


def _list(text, cast=str):
    return tuple(cast(v.strip()) for v in text.split(",") if v.strip())


_S = _read_settings()

RUN_VERSION = _S["run"]["benchmark_version"]
RUN_VARIANTS = _list(_S["run"]["variants"])
RUN_BASELINES = _list(_S["run"]["baselines"])
RUN_FROZEN = _list(_S["run"]["frozen_methods"])
RUN_REQUIRED_DATA = _list(_S["run"]["required_data"])
OUTPUTS = ROOT / _S["run"]["outputs"]

BOOT_SEED = _S["bootstrap"].getint("seed")
BOOT_RESAMPLES = _S["bootstrap"].getint("resamples")
BOOT_BLOCK_M = _S["bootstrap"].getfloat("block_m")
BOOT_LOW = _S["bootstrap"].getfloat("interval_low_pct")
BOOT_HIGH = _S["bootstrap"].getfloat("interval_high_pct")

CHECK_CHANCE = _S["checks"].getfloat("chance_score")
CHECK_CHANCE_TOL = _S["checks"].getfloat("chance_tolerance")
CHECK_NEG_SEED = _S["checks"].getint("negative_control_seed")
CHECK_NEG_SHUFFLES = _S["checks"].getint("negative_control_shuffles")
CHECK_DECIMALS = _S["checks"].getint("compare_decimals")

_sy = _S["synthetic"]
SYN = dict(
    seed=_sy.getint("seed"),
    dev_counts={"NONE": _sy.getint("dev_none"), "LOSS": _sy.getint("dev_loss"), "GROWTH": _sy.getint("dev_growth")},
    test_counts={"NONE": _sy.getint("test_none"), "LOSS": _sy.getint("test_loss"),
                 "GROWTH": _sy.getint("test_growth")},
    density_epoch1=_sy.getfloat("density_epoch1"),
    density_epoch2=_sy.getfloat("density_epoch2"),
    loss_pct=_list(_sy["loss_pct"], float),
    growth_pct=_list(_sy["growth_pct"], float),
    crown_side_min_m=_sy.getfloat("crown_side_min_m"),
    crown_side_max_m=_sy.getfloat("crown_side_max_m"),
    crown_gap_m=_sy.getfloat("crown_gap_m"),
    height_min_m=_sy.getfloat("height_min_m"),
    height_max_m=_sy.getfloat("height_max_m"),
    two_return_share=_sy.getfloat("two_return_share"),
    height_noise_m=_sy.getfloat("height_noise_m"),
    block_m=_sy.getfloat("block_m"),
)


# ----------------------------------------------------------------------------------------------- data and paths
def require_data(items=RUN_REQUIRED_DATA):
    """Stop with exit code DATA_MISSING_EXIT and a clear message if any data item is missing from the repo root."""
    missing = [p for p in items if not (ROOT / p).exists()]
    if missing:
        print(f"{DATA_MESSAGE} (missing at the repository root: {', '.join(missing)})")
        raise SystemExit(DATA_MISSING_EXIT)


def rel(path):
    """Path relative to the repository root, with forward slashes (for printing and tables)."""
    return Path(path).resolve().relative_to(ROOT).as_posix()


# --------------------------------------------------------------------------------------------------- frozen code
def use_harness():
    """Put harness/ on sys.path (once). harness/scorer.py, baselines.py and b2plus.py are imported from there."""
    if str(HARNESS) not in sys.path:
        sys.path.insert(0, str(HARNESS))


def harness_classes():
    """The class labels, as defined in harness/method.py."""
    use_harness()
    from method import CLASSES
    return CLASSES


def _load_file(name, path, extra_path):
    """Import a frozen file under a fixed module name, with its import folder first on sys.path
    (the same procedure as harness/rescore_dev_final.py and final/FREEZE.md describe)."""
    if name in sys.modules:
        return sys.modules[name]
    if str(extra_path) not in sys.path:
        sys.path.insert(0, str(extra_path))
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


def load_method(key):
    """Method class for a key: B0-B4 and B2+ from harness/, PRIMARY and SECONDARY from final/ (frozen files).

    final/FREEZE.md asks for one Python process per frozen method: both cache per-pair tables by id(pair). The
    numbered scripts do that. In a single process (tests, notebook) keep every pair object alive while it is in use,
    so no id(pair) is reused."""
    if key == "PRIMARY":
        return _load_file("method_frozen", FINAL / "method_frozen.py", FINAL / "primary_imports").Idea04
    if key == "SECONDARY":
        return _load_file("method_secondary_frozen", FINAL / "method_secondary_frozen.py",
                          FINAL / "secondary_imports").Idea
    use_harness()
    if key == "B2+":
        from b2plus import B2Plus
        return B2Plus
    from baselines import METHODS_V3
    return METHODS_V3[key]


# -------------------------------------------------------------------------------------------------- freeze check
# The hash of final/FREEZE_HARNESS.md itself cannot be inside that file. It was recorded in the project's working log
# (05_PlanA/logs/block2_log.md, Block 4b, 17:59:34; not in this repository) and in 07_Repo/STAGING_REPORT.md.
FREEZE_HARNESS_SHA256 = "8a78001bf801ae84f6961f7af4e19afbddf30a89c985e53edd2fac9a99988bbd"
# Frozen files withheld from the repository on purpose: none. (config_v2.ini was withheld in the first build and
# added on 7 Dec 2026, byte-identical, after a check found no absolute path, user name or machine name in it.)
WITHHELD = {}
# Byte-identical copies required by final/run_locked_once_v2.py (check 5, "identical").
IDENTICAL = (("harness/method.py", "final/primary_imports/method.py"),
             ("harness/method.py", "final/secondary_imports/method.py"),
             ("harness/baselines.py", "final/secondary_imports/baselines.py"))


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def freeze_records():
    """[(file relative to the repo root, expected SHA-256, source record)] from final/FREEZE.md and
    final/FREEZE_HARNESS.md, plus FREEZE_HARNESS.md itself."""
    hexre = re.compile(r"\b[0-9a-f]{64}\b")
    out = []
    for line in (FINAL / "FREEZE.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 5 and cells[0] in ("PRIMARY", "SECONDARY") and hexre.fullmatch(cells[4]):
            out.append(("final/" + cells[1], cells[4], "final/FREEZE.md"))
    for line in (FINAL / "FREEZE_HARNESS.md").read_text(encoding="utf-8").splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) == 2 and hexre.fullmatch(cells[1]):
            out.append((cells[0], cells[1], "final/FREEZE_HARNESS.md"))
    out.append(("final/FREEZE_HARNESS.md", FREEZE_HARNESS_SHA256, "working log (Block 4b)"))
    return out


def verify_freeze():
    """Read-only. Returns (rows, identical_rows). Row status: match, MISMATCH, MISSING or withheld."""
    rows = []
    for rel_path, expected, source in freeze_records():
        p = ROOT / rel_path
        if not p.exists():
            status, actual = ("withheld" if rel_path in WITHHELD else "MISSING"), ""
        else:
            actual = sha256(p)
            status = "match" if actual == expected else "MISMATCH"
        rows.append(dict(file=rel_path, source=source, expected=expected, actual=actual, status=status))
    ident = [dict(a=a, b=b, identical=sha256(ROOT / a) == sha256(ROOT / b)) for a, b in IDENTICAL]
    return rows, ident


# ------------------------------------------------------------------------------------------------------ scoring
def primary(y_true, y_pred):
    """Primary score: mean of the three class recalls (harness/scorer.py)."""
    use_harness()
    import scorer
    return scorer.primary(np.asarray(y_true, dtype=object), np.asarray(y_pred, dtype=object))


def fit_predict(key, fit_pair, fit_truth, target_pair):
    """Fit one method on every crown of fit_pair, predict every crown of target_pair. Returns a pandas Series
    treeID -> class (the design of the locked test: fit on DEV, predict the other window once)."""
    import pandas as pd
    m = load_method(key)()
    m.fit([fit_pair], fit_truth.copy())
    pred = pd.Series(m.predict(target_pair))
    pred.index = pred.index.astype(int)
    return pred.sort_index()


def dev_cross_validate(key, pair, truth):
    """4-fold cross-validation by dev_fold with the harness scorer (harness/scorer.py evaluate)."""
    use_harness()
    import scorer
    return scorer.evaluate(load_method(key), pair, truth)


# --------------------------------------------------------------------------------------------------- statistics
def block_index(x, y, block_m=BOOT_BLOCK_M):
    """0-based block index of each crown: cell (floor(x / block_m), floor(y / block_m)) of its outline centroid."""
    bx = np.floor(np.asarray(x, float) / block_m).astype(np.int64)
    by = np.floor(np.asarray(y, float) / block_m).astype(np.int64)
    _, idx = np.unique(np.c_[bx, by], axis=0, return_inverse=True)
    return idx.ravel()


def paired_block_bootstrap(y_true, preds, blocks, reference, seed=BOOT_SEED, resamples=BOOT_RESAMPLES,
                           low=BOOT_LOW, high=BOOT_HIGH):
    """Paired spatial block bootstrap of score(method) - score(reference), as described in docs/STATS.md.

    y_true: (n,) true classes; preds: {method: (n,) predicted classes}, must include `reference`;
    blocks: (n,) block index of each crown. Each resample draws as many blocks as there are, with replacement,
    and every method is scored on the same draw. Returns a list of dicts, one per method other than reference."""
    classes = harness_classes()
    y = np.asarray(y_true, dtype=object)
    blocks = np.asarray(blocks)
    nb = int(blocks.max()) + 1
    n = np.stack([np.bincount(blocks[y == c], minlength=nb) for c in classes], axis=1).astype(float)
    hits = {m: np.stack([np.bincount(blocks[(y == c) & (np.asarray(p, dtype=object) == c)], minlength=nb)
                         for c in classes], axis=1).astype(float) for m, p in preds.items()}
    rng = np.random.default_rng(seed)
    sel = rng.integers(0, nb, size=(resamples, nb))
    cnt = np.bincount((np.arange(resamples)[:, None] * nb + sel).ravel(),
                      minlength=resamples * nb).reshape(resamples, nb).astype(float)
    N = cnt @ n
    Nn = np.where(N == 0, np.nan, N)
    score = {m: np.nanmean((cnt @ h) / Nn, axis=1) for m, h in hits.items()}
    point = {m: primary(y, p) for m, p in preds.items()}
    out = []
    for m in preds:
        if m == reference:
            continue
        d = score[m] - score[reference]
        ok = np.isfinite(d)
        lo, hi = np.percentile(d[ok], [low, high])
        out.append(dict(comparison=f"{m} - {reference}", score_method=point[m], score_reference=point[reference],
                        point_estimate=point[m] - point[reference], ci95_low=float(lo), ci95_high=float(hi),
                        share_resamples_le_0=float((d[ok] <= 0).mean()), n_crowns=int(len(y)), n_blocks=nb,
                        resamples=resamples, resamples_with_empty_class=int((N == 0).any(axis=1).sum()),
                        seed=seed))
    return out


def shuffled_label_scores(y_true, y_pred, seed=CHECK_NEG_SEED, shuffles=CHECK_NEG_SHUFFLES):
    """Negative control: primary score of a fixed prediction against randomly permuted true labels, once per
    shuffle (vectorised). The expected value is 1/3 whatever the prediction."""
    classes = harness_classes()
    y = np.asarray(y_true, dtype=object)
    p = np.asarray(y_pred, dtype=object)
    rng = np.random.default_rng(seed)
    T = y[np.argsort(rng.random((shuffles, len(y))), axis=1)]
    rec = [((T == c) & (p == c)[None, :]).sum(axis=1) / (T == c).sum(axis=1) for c in classes]
    return np.mean(rec, axis=0)


# ----------------------------------------------------------------------------------------------- synthetic data
def _crown_layout(counts, side, gap, x0, y0, rng):
    """Crown cells on a grid split into four quadrants (dev_fold 1 SW, 2 SE, 3 NW, 4 NE); side = largest crown.
    Each class count is split evenly over the four quadrants. Returns arrays cx, cy (cell centres), fold, cls,
    window extent, grid pitch and the cell -> crown lookup."""
    for c, k in counts.items():
        if k % 4:
            raise ValueError(f"synthetic count for {c} ({k}) must divide by 4")
    per_fold = sum(counts.values()) // 4
    q = int(np.ceil(np.sqrt(per_fold)))                    # quadrant is q x q cells
    pitch = side + gap
    lookup = np.full((2 * q, 2 * q), -1, dtype=np.int64)  # grid cell (column, row) -> crown index, -1 = no crown
    cx, cy, fold, cls = [], [], [], []
    for f, (qx, qy) in zip((1, 2, 3, 4), ((0, 0), (1, 0), (0, 1), (1, 1))):
        labels = np.concatenate([[c] * (k // 4) for c, k in counts.items()])
        rng.shuffle(labels)
        cells = [(i, j) for j in range(q) for i in range(q)][:per_fold]
        for (i, j), lab in zip(cells, labels):
            lookup[qx * q + i, qy * q + j] = len(cx)
            cx.append(x0 + (qx * q + i) * pitch + pitch / 2)
            cy.append(y0 + (qy * q + j) * pitch + pitch / 2)
            fold.append(f); cls.append(lab)
    return (np.array(cx), np.array(cy), np.array(fold), np.array(cls, dtype=object), 2 * q * pitch, pitch,
            lookup)


def _epoch(rng, density, extent, pitch, lookup, x0, y0, cx, cy, sides, heights, two_share, noise):
    """Point arrays of one epoch: pulses uniform over the window; a pulse over a crown returns the crown surface
    (dome, highest at the centre) plus noise, and with probability two_share a second return inside the crown.
    Ground returns sit near 0 m and are removed by the version 4 floor, as in the benchmark."""
    n = rng.poisson(density * extent * extent)
    x = x0 + rng.random(n) * extent
    y = y0 + rng.random(n) * extent
    gi = np.minimum(((x - x0) // pitch).astype(np.int64), lookup.shape[0] - 1)
    gj = np.minimum(((y - y0) // pitch).astype(np.int64), lookup.shape[1] - 1)
    j = lookup[gi, gj]
    jj = np.maximum(j, 0)
    half = sides[jj] / 2
    inside = (j >= 0) & (np.abs(x - cx[jj]) <= half) & (np.abs(y - cy[jj]) <= half)
    j = np.where(inside, jj, 0)
    r = np.sqrt((x - cx[j]) ** 2 + (y - cy[j]) ** 2) / (sides[j] / 2 * np.sqrt(2))
    surf = np.where(inside, heights[j] * (1.0 - 0.6 * r ** 2), 0.0)
    h1 = np.abs(surf + rng.normal(0, noise, n))
    two = inside & (rng.random(n) < two_share)
    h2 = h1[two] * rng.random(two.sum())
    xs = np.concatenate([x, x[two]]); ys = np.concatenate([y, y[two]])
    # benchmark version 4 floor and rounding (scripts/noise_v4.py): keep hag >= 0.5 m, round to 0.01 m
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    from noise_v4 import MIN_HAG, STEP
    hag = np.round(np.concatenate([h1, h2]) / STEP) * STEP
    rn = np.concatenate([np.ones(n, np.uint8), np.full(two.sum(), 2, np.uint8)])
    nr = np.concatenate([np.where(two, 2, 1).astype(np.uint8), np.full(two.sum(), 2, np.uint8)])
    tid = np.concatenate([np.where(inside, j + 1, 0), np.where(inside, j + 1, 0)[two]]).astype(np.int64)
    keep = hag >= MIN_HAG
    return dict(x=xs[keep].astype("float64"), y=ys[keep].astype("float64"), hag=hag[keep].astype("float64"),
                return_number=rn[keep], number_of_returns=nr[keep], crown_id=tid[keep])


def make_window(rng, counts, x0, y0, first_id, variant="DENSITY", window="SYNTHETIC", p=SYN):
    """One synthetic window: a pair dict in the loader's format (harness/loader.py) and its truth table.
    LOSS and GROWTH crowns are planted by scaling every epoch2 height of the crown, as the version 2 LOSS edit
    does; NONE crowns are unchanged. true_change_pct is the planted percentage."""
    import geopandas as gpd
    import pandas as pd
    from shapely.geometry import box
    cx, cy, fold, cls, extent, pitch, lookup = _crown_layout(counts, p["crown_side_max_m"], p["crown_gap_m"],
                                                             x0, y0, rng)
    k = len(cx)
    sides = rng.uniform(p["crown_side_min_m"], p["crown_side_max_m"], k)
    heights = rng.uniform(p["height_min_m"], p["height_max_m"], k)
    pct = np.zeros(k)
    for c, sizes in (("LOSS", p["loss_pct"]), ("GROWTH", p["growth_pct"])):
        m = cls == c
        pct[m] = np.resize(np.array(sizes) * (-1 if c == "LOSS" else 1), m.sum())
    geo = (extent, pitch, lookup, x0, y0, cx, cy, sides)
    e1 = _epoch(rng, p["density_epoch1"], *geo, heights, p["two_return_share"], p["height_noise_m"])
    e2 = _epoch(rng, p["density_epoch2"], *geo, heights * (1 + pct / 100), p["two_return_share"],
                p["height_noise_m"])
    ids = first_id + np.arange(k)
    for e in (e1, e2):
        e["crown_id"] = np.where(e["crown_id"] > 0, first_id - 1 + e["crown_id"], 0).astype(np.int64)
    crowns = gpd.GeoDataFrame({"treeID": ids.astype("int64")},
                              geometry=[box(a - s / 2, b - s / 2, a + s / 2, b + s / 2)
                                        for a, b, s in zip(cx, cy, sides)], crs="EPSG:32736")
    pair = {"window": window, "variant": variant, "epoch1": e1, "epoch2": e2, "crowns": crowns}
    truth = pd.DataFrame({"treeID": ids.astype(int), "variant": variant, "true_class": cls, "true_change_pct": pct,
                          "dev_fold": fold.astype(int), "cx": cx, "cy": cy})
    return pair, truth


def make_synthetic(seed=SYN["seed"], dev_counts=SYN["dev_counts"], test_counts=SYN["test_counts"]):
    """Two synthetic windows with disjoint crown IDs and disjoint extents: 'dev' (cross-validation, fitting) and
    'test' (fit on dev once, predict once). Returns dict(dev=(pair, truth), test=(pair, truth))."""
    rng = np.random.default_rng(seed)
    dev = make_window(rng, dev_counts, 0.0, 0.0, 1, window="SYN_DEV")
    far = 10 * (SYN["crown_side_max_m"] + SYN["crown_gap_m"]) * np.sqrt(sum(dev_counts.values()))
    test = make_window(rng, test_counts, far, 0.0, 100001, window="SYN_TEST")
    return {"dev": dev, "test": test}


TRUTH_COLS = ["treeID", "variant", "true_class", "true_change_pct", "dev_fold"]


def run_synthetic_pipeline(data, methods=None, bootstrap_resamples=BOOT_RESAMPLES):
    """End to end on synthetic data: CV on dev, fit on dev and predict test once, then the paired block bootstrap
    against B2+ on the test window. Returns dict(cv={key: mean}, test={key: score}, preds={key: Series},
    bootstrap=[rows])."""
    methods = methods or (RUN_BASELINES + RUN_FROZEN)
    (dp, dt), (tp, tt) = data["dev"], data["test"]
    cv, test, preds = {}, {}, {}
    for key in methods:
        cv[key] = dev_cross_validate(key, dp, dt[TRUTH_COLS])["cv"]["mean"]
        preds[key] = fit_predict(key, dp, dt[TRUTH_COLS], tp)
        test[key] = primary(tt["true_class"], preds[key].loc[tt["treeID"]])
    blocks = block_index(tt["cx"], tt["cy"], block_m=SYN["block_m"])
    boot = paired_block_bootstrap(tt["true_class"], {k: preds[k].loc[tt["treeID"]].to_numpy() for k in methods},
                                  blocks, reference=RUN_BASELINES[0], resamples=bootstrap_resamples)
    return {"cv": cv, "test": test, "preds": preds, "bootstrap": boot}


def checks_passed(step):
    print(f"Checks passed: {step}")


# ------------------------------------------------------------------------------- development-window runs (03, 04)
PAPER_PACK = ROOT / "results" / "paper_pack"


def read_table(name):
    import pandas as pd
    return pd.read_csv(PAPER_PACK / name)


def window_boxes():
    """{role: (x0, y0, x1, y1)} of each window including the read buffer, from config_v2.ini only (no data read)."""
    c = configparser.ConfigParser(inline_comment_prefixes=None); c.optionxform = str
    c.read(ROOT / "config_v2.ini", encoding="utf-8")
    buf = float(c["params"]["buffer_m"])
    out = {}
    for s in c.sections():
        if s.startswith("window:"):
            w = c[s]; x0, y0, size = float(w["x0"]), float(w["y0"]), float(w["size"])
            out[w["role"]] = (x0 - buf, y0 - buf, x0 + size + buf, y0 + size + buf)
    return out


def assert_windows_disjoint():
    b = window_boxes()
    assert set(b) == {"DEV", "LOCKED"}, f"expected DEV and LOCKED windows, found {sorted(b)}"
    (a0, a1, a2, a3), (b0, b1, b2, b3) = b["DEV"], b["LOCKED"]
    assert a2 <= b0 or b2 <= a0 or a3 <= b1 or b3 <= a1, "DEV and LOCKED windows (with buffer) overlap"


def dev_child(key):
    """Score one method on the DEV window, both variants, 4-fold CV (harness/scorer.py evaluate), and write
    reproduce/outputs/dev_<key>.json and dev_<key>_oof.csv. Runs in its own process (see load_method)."""
    import json
    import pandas as pd
    M = load_method(key)                 # frozen files first, before the harness scorer (as rescore_dev_final.py)
    use_harness()
    import loader as L
    import scorer as S
    t1 = read_table("T1_benchmark.csv")
    wid = L.dev_window(RUN_VERSION)
    pairs = {v: L.load_pair(wid, v, RUN_VERSION) for v in RUN_VARIANTS}       # kept alive: methods cache by id(pair)
    summary, oofs = {"key": key, "dev_window": wid}, []
    for v, p in pairs.items():
        t = L.load_truth(wid, v, RUN_VERSION)[TRUTH_COLS]
        want = t1[(t1["role"] == "DEV") & (t1["variant"] == v)].set_index("item")["value"].astype(int)
        assert len(t) == len(p["crowns"]) == want["crowns (all)"], f"{v}: crown count"
        for c in harness_classes():
            assert int((t["true_class"] == c).sum()) == want[f"crowns true {c}"], f"{v}: {c} count"
        assert sorted(t["dev_fold"].unique()) == [1, 2, 3, 4]
        ev = S.evaluate(M, p, t)
        assert ev["n_covered"] == want["covered crowns (>= 1 epoch1 return >= 1.3 m)"], f"{v}: covered count"
        neg = shuffled_label_scores(ev["cv"]["oof"]["true_class"], ev["cv"]["oof"]["pred"])
        summary[v] = {"mean": ev["cv"]["mean"], "folds": [float(f) for f in ev["cv"]["fold_scores"]],
                      "covered_mean": ev["cv_covered"]["mean"], "n_crowns": ev["n_crowns"],
                      "n_covered": ev["n_covered"], "negative_control_mean": float(neg.mean())}
        o = ev["cv"]["oof"].copy(); o.insert(0, "variant", v); o.insert(0, "method", key)
        oofs.append(o)
        print(f"{key:10s} {v:13s} CV mean {ev['cv']['mean']:.6f} folds {np.round(ev['cv']['fold_scores'], 4)} "
              f"covered {ev['cv_covered']['mean']:.6f} shuffled-label control {neg.mean():.4f}", flush=True)
    OUTPUTS.mkdir(parents=True, exist_ok=True)
    fn = key.replace("+", "plus")
    (OUTPUTS / f"dev_{fn}.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    pd.concat(oofs, ignore_index=True).to_csv(OUTPUTS / f"dev_{fn}_oof.csv", index=False)


def compare_with_t2(summary, decimals=CHECK_DECIMALS):
    """Rows comparing a dev_child summary with results/paper_pack/T2_dev_scores.csv."""
    t2 = read_table("T2_dev_scores.csv")
    rows = []
    for v in RUN_VARIANTS:
        ref = t2[(t2["method"] == summary["key"]) & (t2["variant"] == v)].iloc[0]
        got = [summary[v]["mean"], *summary[v]["folds"], summary[v]["covered_mean"]]
        want = [ref["primary_mean_of_4_folds"], ref["fold1"], ref["fold2"], ref["fold3"], ref["fold4"],
                ref["covered_mean_of_4_folds"]]
        for name, g, w in zip(("mean", "fold1", "fold2", "fold3", "fold4", "covered_mean"), got, want):
            rows.append(dict(method=summary["key"], variant=v, item=name, rescored=g, published=float(w),
                             equal_at_decimals=round(g, decimals) == round(float(w), decimals),
                             exactly_equal=g == float(w)))
    return rows


def dev_driver(keys, script):
    """Parent process of steps 03 and 04: checks, then one child per method, then the comparison with T2."""
    import json
    require_data()
    assert_windows_disjoint()
    checks_passed("data present; DEV and LOCKED windows do not overlap (config_v2.ini)")
    import subprocess
    rows = []
    for key in keys:
        r = subprocess.run([sys.executable, "-B", str(script), "--one", key], cwd=str(ROOT))
        if r.returncode != 0:
            print(f"{key} failed (exit {r.returncode})")
            return 1
        s = json.loads((OUTPUTS / f"dev_{key.replace('+', 'plus')}.json").read_text(encoding="utf-8"))
        for v in RUN_VARIANTS:
            assert abs(s[v]["negative_control_mean"] - CHECK_CHANCE) < CHECK_CHANCE_TOL, f"{key} {v}: control"
        rows += compare_with_t2(s)
    width = max(len(r["method"]) for r in rows)
    for r in rows:
        print(f"  {r['method']:<{width}} {r['variant']:13s} {r['item']:13s} rescored {r['rescored']:.6f} "
              f"published {r['published']:.6f} {'same' if r['equal_at_decimals'] else 'DIFFERENT'}"
              f"{' (exact)' if r['exactly_equal'] else ''}")
    if not all(r["equal_at_decimals"] for r in rows):
        print(f"Rescored DEV scores differ from results/paper_pack/T2_dev_scores.csv at {CHECK_DECIMALS} decimals")
        return 1
    checks_passed(f"{len(rows)} DEV scores reproduce results/paper_pack/T2_dev_scores.csv at {CHECK_DECIMALS} "
                  "decimals; shuffled-label controls near 1/3")
    return 0
