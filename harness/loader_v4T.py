"""Block 4b: loader for the DEV-only robustness pair set v4T (scripts/build_v4T.py). Same pair dict as
loader.load_pair(DEV, variant, "v4"):
  epoch1: benchmark_v4T copy of the v2 epoch1 file, u scale, noise_v4.apply_v4 (identical to v4);
  epoch2: benchmark_v4T epoch2 file, u scale, keep hag >= 0.5 m, add the stored per-point noise
          (key_v4T/noise/<variant>_epoch2_noise.npy), round to 0.01 m (the apply_v4 expression).
Key files are read with locked_lib_v2._window_csv (DEV lines only). There is no LOCKED v4T: DEV window only."""
from __future__ import annotations

import numpy as np
import pandas as pd
import geopandas as gpd

import loader as L
import locked_lib_v2 as K
from noise_v4 import MIN_HAG, STEP

ROOT = L.ROOT
BENCH_T = ROOT / "benchmark_v4T"
KEY_T = ROOT / "key_v4T"


def _dev():
    w = L.dev_window("v4")
    if L.window_info(w, "v4")["role"] != "DEV":
        raise PermissionError("v4T is DEV only")
    return w


def load_pair_v4T(variant):
    wid = _dev()
    if variant not in ("DENSITY", "DENSITY_LINE"):
        raise ValueError(variant)
    w = L.window_info(wid, "v4")
    d = BENCH_T / wid / variant
    buf = float(L.cfg("v4")["params"]["buffer_m"])
    x0, y0, s = w["x0"], w["y0"], w["size"]
    bbox = (x0 - buf, y0 - buf, x0 + s + buf, y0 + s + buf)
    g = gpd.read_file(d / "crowns.gpkg", layer="crowns")
    g = g[["treeID", "geometry"]].copy()
    g["treeID"] = g["treeID"].astype("int64")
    crowns = g.sort_values("treeID").reset_index(drop=True)
    lab, tr = L.CP.label_grid(crowns)
    umap = K.nuisance_any(wid)
    out = {"window": wid, "variant": variant}
    for ep in ("epoch1", "epoch2"):
        pts = L.CP.read_points([str(d / f"{ep}.laz")], bbox, fields=("return_number", "number_of_returns"))
        hag = L.CP.normalise(pts["x"], pts["y"], pts["z"], str(d / "dtm.tif"), pts["z_scale"])
        cid = L.CP.assign(pts["x"], pts["y"], lab, tr).astype("int64")
        hag = L.scale_hag(hag, cid, umap, pts["z_scale"])
        if ep == "epoch1":
            keep, hag = L.apply_v4(hag, wid, variant, ep)
        else:
            noise = np.load(KEY_T / "noise" / f"{variant}_epoch2_noise.npy")
            keep = hag >= MIN_HAG
            if len(noise) != len(hag) or not np.array_equal(keep, ~np.isnan(noise)):
                raise RuntimeError("stored v4T noise does not match the epoch2 file")
            hag = np.round((hag[keep] + noise[keep]) / STEP) * STEP
        out[ep] = {"x": pts["x"][keep].astype("float64"), "y": pts["y"][keep].astype("float64"),
                   "hag": hag.astype("float64"), "return_number": pts["return_number"][keep].astype("uint8"),
                   "number_of_returns": pts["number_of_returns"][keep].astype("uint8"), "crown_id": cid[keep]}
    out["crowns"] = crowns
    return out


def load_truth_v4T(variant=None):
    wid = _dev()
    t = K._window_csv(KEY_T / "truth.csv", wid)
    t = t[t["window_id"] == wid]
    if variant is not None:
        t = t[t["variant"] == variant]
    t = t.rename(columns={"crown_id": "treeID"}).reset_index(drop=True)
    t["dev_fold"] = t["dev_fold"].astype(int)
    return t
