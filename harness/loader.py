"""Plan A harness loader: the only way methods see benchmark data.

load_pair(window, variant) -> pair dict
    pair["window"], pair["variant"]                         : str
    pair["epoch1"], pair["epoch2"]                          : dict of numpy arrays, one entry per point
        x, y               float64, EPSG:32736 metres
        hag                float64, Z minus DTM (cell lookup, no interpolation), re-quantised to the LAS Z scale
                           exactly as scripts/crown_p95.py normalise()
        return_number      uint8
        number_of_returns  uint8
        crown_id           int64, treeID of the crown cell holding the point (0 = no crown), same 1 m label-grid
                           assignment as scripts/crown_p95.py (label_grid + assign on the pair's crowns layer)
    pair["crowns"]                                          : GeoDataFrame with columns treeID, geometry only

Version: every public function takes version="v1" (config.ini: benchmark/, key/), "v2" (config_v2.ini:
benchmark_v2/, key_v2/) or "v3" (version 2 files, hag of analysed-crown points multiplied by the per-crown u of
key_v3/nuisance.csv in both epochs and re-quantised; truth from key_v3/truth.csv) or "v4" (v3, then
keep hag >= 0.5 m, add uniform +-0.005 m noise, round to 0.01 m; scripts/noise_v4.py; truth from key_v4/truth.csv). Default v1, so version-1 results stay reproducible.

Nothing else is returned. Points are read over the window + buffer (config.ini [params] buffer_m), as crown_p95.run.
The LOCKED window is refused: this block computes nothing on it.
All paths come from config.ini, relative to 05_PlanA.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import geopandas as gpd

HARNESS = Path(__file__).resolve().parent
ROOT = HARNESS.parent                                   # 05_PlanA
sys.path.insert(0, str(ROOT / "scripts"))
import configparser                                    # noqa: E402
import planA_config as C                               # noqa: E402  (config.ini reader of the build)
import crown_p95 as CP                                 # noqa: E402  (reference metric; reused for exact equality)
from nuisance_v3 import scale_hag                      # noqa: E402  (version 3 scaling, shared with build_truth_v3.py)
from noise_v4 import apply_v4                          # noqa: E402  (version 4 floor + noise, shared with build_truth_v4.py)

CONFIG_FILES = {"v1": "config.ini", "v2": "config_v2.ini", "v3": "config_v2.ini", "v4": "config_v2.ini"}
# v4 = v3, then on every point of both epochs: keep hag >= 0.5 m, add uniform +-0.005 m noise (one seed per epoch file,
# scripts/noise_v4.py), round to 0.01 m; truth in key_v4.
KEY_V4 = ROOT / "key_v4"
# v3 = version 2 files + per-crown common scale u (key_v3/nuisance.csv) applied to hag in BOTH epochs; truth in key_v3.
KEY_V3 = ROOT / "key_v3"


def nuisance(window):
    """Harness side only: {treeID: u} for one window (version 3). Never returned to a method."""
    import pandas as pd
    n = pd.read_csv(KEY_V3 / "nuisance.csv")
    n = n[n["window_id"] == window]
    return dict(zip(n["treeID"].astype(int), n["u"].astype(float)))
_CFGS = {}


def cfg(version="v1"):
    if version not in _CFGS:
        c = configparser.ConfigParser(inline_comment_prefixes=None); c.optionxform = str
        if not c.read(ROOT / CONFIG_FILES[version], encoding="utf-8"):
            raise FileNotFoundError(CONFIG_FILES[version])
        _CFGS[version] = c
    return _CFGS[version]


def cpath(key, version="v1"):
    return (ROOT / cfg(version)["paths"][key]).resolve()

EPOCH_FIELDS = ("x", "y", "hag", "return_number", "number_of_returns", "crown_id")
CROWN_FIELDS = ("treeID", "geometry")
PAIR_KEYS = ("window", "variant", "epoch1", "epoch2", "crowns")


def window_info(window, version="v1"):
    s = cfg(version)[f"window:{window}"]
    return dict(site=s["site"], x0=float(s["x0"]), y0=float(s["y0"]), size=float(s["size"]), role=s.get("role", ""))


def pair_dir(window, variant, version="v1"):
    return cpath("benchmark", version) / window / variant


def _check_allowed(window, variant, version="v1"):
    w = window_info(window, version)
    if w["role"] != "DEV":
        raise PermissionError(f"{window} has role {w['role']}; block 2 loads DEV only")
    variants = [v.strip() for v in cfg(version)["params"]["variants"].split(",")]
    if variant not in variants:
        raise ValueError(f"unknown variant {variant}")
    return w


def load_crowns(window, variant, version="v1"):
    """Crown outlines: treeID and geometry only (crowns layer of the pair's crowns.gpkg)."""
    _check_allowed(window, variant, version)
    g = gpd.read_file(pair_dir(window, variant, version) / "crowns.gpkg", layer="crowns")
    g = g[["treeID", "geometry"]].copy()
    g["treeID"] = g["treeID"].astype("int64")
    return g.sort_values("treeID").reset_index(drop=True)


def load_pair(window, variant, version="v1"):
    w = _check_allowed(window, variant, version)
    d = pair_dir(window, variant, version)
    buf = float(cfg(version)["params"]["buffer_m"])
    x0, y0, s = w["x0"], w["y0"], w["size"]
    bbox = (x0 - buf, y0 - buf, x0 + s + buf, y0 + s + buf)
    crowns = load_crowns(window, variant, version)
    lab, tr = CP.label_grid(crowns)
    umap = nuisance(window) if version in ("v3", "v4") else None
    out = {"window": window, "variant": variant}
    for ep in ("epoch1", "epoch2"):
        pts = CP.read_points([str(d / f"{ep}.laz")], bbox, fields=("return_number", "number_of_returns"))
        hag = CP.normalise(pts["x"], pts["y"], pts["z"], str(d / "dtm.tif"), pts["z_scale"])
        cid = CP.assign(pts["x"], pts["y"], lab, tr).astype("int64")
        if umap is not None:
            hag = scale_hag(hag, cid, umap, pts["z_scale"])
        keep = slice(None)
        if version == "v4":
            keep, hag = apply_v4(hag, window, variant, ep)
        out[ep] = {
            "x": pts["x"][keep].astype("float64"),
            "y": pts["y"][keep].astype("float64"),
            "hag": hag.astype("float64"),
            "return_number": pts["return_number"][keep].astype("uint8"),
            "number_of_returns": pts["number_of_returns"][keep].astype("uint8"),
            "crown_id": cid[keep],
        }
    out["crowns"] = crowns
    return out


def dev_window(version="v1"):
    c = cfg(version)
    devs = [s.split(":", 1)[1] for s in c.sections() if s.startswith("window:") and c[s].get("role") == "DEV"]
    if len(devs) != 1:
        raise RuntimeError(f"expected one DEV window, got {devs}")
    return devs[0]


def load_truth(window, variant=None, version="v1"):
    """Truth rows for the DEV window only (harness side; never passed whole to a method)."""
    import pandas as pd
    if window_info(window, version)["role"] != "DEV":
        raise PermissionError("truth is read for the DEV window only in block 2")
    kdir = {"v3": KEY_V3, "v4": KEY_V4}.get(version) or cpath("key", version)
    t = pd.read_csv(kdir / "truth.csv")
    t = t[t["window_id"] == window]
    if variant is not None:
        t = t[t["variant"] == variant]
    t = t.rename(columns={"crown_id": "treeID"}).reset_index(drop=True)
    t["dev_fold"] = t["dev_fold"].astype(int)
    return t
