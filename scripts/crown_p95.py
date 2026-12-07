"""Per-crown P95 of height above ground from a LAS/LAZ window, fixed crown polygons and a fixed 1 m DTM.

Python port of the A5 crown-P95 procedure (laspy, numpy, rasterio, geopandas; no R):
  * normalisation  = lidR::normalize_height(las, <raster DTM>): DTM value of the cell containing the point
                     (no interpolation), Z - DTM, then re-quantised to the LAS Z scale;
  * crown assignment = 1 m crown-label grid rasterised from the fixed polygons (A5 used the label raster;
                     polygons are unions of 1 m cells, one crown per point; terra cellFromXY floor convention);
  * crown set      = treetop inside the window (half-open bounds) and treetop height >= min_crown_height (3 m);
  * P95            = numpy percentile 'linear' (== R quantile type 7) of heights >= min_point_height (1.3 m),
                     returns = "all" (DEFAULT; A5 definition, confirmed at the block-1 gate 2026-11-22) or "first" (return_number == 1).

CLI:
  python crown_p95.py --las a.laz [b.laz ...] --crowns crowns.gpkg --dtm dtm.tif \
         --window X0 Y0 SIZE [--buffer 20] [--returns all|first] --out crown_p95.csv
"""
from __future__ import annotations

import argparse
import math
import numpy as np
import pandas as pd
import geopandas as gpd
import laspy
import rasterio
from rasterio import features
from rasterio.transform import from_origin

CHUNK = 5_000_000


# ---------------------------------------------------------------- reading
def read_points(paths, bbox, fields=("return_number", "point_source_id")):
    """Read points with bbox[0] <= x < bbox[2] and bbox[1] <= y < bbox[3] from one or more LAS/LAZ files.
    Returns dict of numpy arrays: x, y, z (scaled, float64), z_scale, plus requested fields."""
    xmin, ymin, xmax, ymax = bbox
    out = {k: [] for k in ("x", "y", "z", *fields)}
    zscales = set()
    for p in paths:
        with laspy.open(p) as r:
            h = r.header
            if h.maxs[0] < xmin or h.mins[0] >= xmax or h.maxs[1] < ymin or h.mins[1] >= ymax:
                continue
            zscales.add(float(h.scales[2]))
            for c in r.chunk_iterator(CHUNK):
                x = np.asarray(c.x); y = np.asarray(c.y)
                m = (x >= xmin) & (x < xmax) & (y >= ymin) & (y < ymax)
                if not m.any():
                    continue
                out["x"].append(x[m]); out["y"].append(y[m]); out["z"].append(np.asarray(c.z)[m])
                for f in fields:
                    out[f].append(np.asarray(c[f])[m])
    if len(zscales) != 1:
        raise ValueError(f"expected one Z scale across overlapping files, got {zscales}")
    res = {k: (np.concatenate(v) if v else np.empty(0)) for k, v in out.items()}
    res["z_scale"] = zscales.pop()
    return res


# ---------------------------------------------------------------- normalisation
def normalise(x, y, z, dtm_path, z_scale):
    """lidR normalize_height(las, raster): cell lookup (no interpolation), Z - DTM, quantise to z_scale."""
    with rasterio.open(dtm_path) as src:
        a = src.read(1, masked=True)
        t = src.transform
        if t.b != 0 or t.d != 0:
            raise ValueError("rotated DTM not supported")
        col = np.floor((x - t.c) / t.a).astype(np.int64)
        row = np.floor((y - t.f) / t.e).astype(np.int64)
        inside = (row >= 0) & (row < src.height) & (col >= 0) & (col < src.width)
        g = np.full(x.shape, np.nan)
        vals = a.filled(np.nan)
        g[inside] = vals[row[inside], col[inside]]
    n_na = int(np.isnan(g).sum())
    if n_na:
        # lidR falls back to nearest DTM cell; not implemented here -> fail loudly rather than guess
        raise ValueError(f"{n_na} points have no DTM value; nearest-neighbour fallback not implemented")
    zn = z - g
    zn = np.round(zn / z_scale) * z_scale     # lidR fast_quantization with Z offset 0
    return zn


# ---------------------------------------------------------------- crowns
def load_crowns(gpkg, window, min_crown_height=3.0):
    """Crown polygons + treetop-in-window membership (A5 rule) + treetop height filter."""
    x0, y0, s = window
    crowns = gpd.read_file(gpkg, layer="crowns")
    tt = gpd.read_file(gpkg, layer="treetops")
    tx, ty = tt.geometry.x.to_numpy(), tt.geometry.y.to_numpy()
    tt["in_window"] = (tx >= x0) & (tx < x0 + s) & (ty >= y0) & (ty < y0 + s)
    keep = set(tt.loc[tt["in_window"] & (tt["height"] >= min_crown_height), "treeID"].astype(int))
    crowns["treeID"] = crowns["treeID"].astype(int)
    sel = crowns[crowns["treeID"].isin(keep)].copy()
    return crowns, sel


def label_grid(crowns, res=1.0):
    """Rasterise ALL crown polygons (not only selected) onto a 1 m grid aligned to integer metres.
    Using all polygons reproduces A5's label raster; points in non-selected crowns get no crown."""
    xmin, ymin, xmax, ymax = crowns.total_bounds
    xmin, ymin = math.floor(xmin / res) * res, math.floor(ymin / res) * res
    xmax, ymax = math.ceil(xmax / res) * res, math.ceil(ymax / res) * res
    w, h = int(round((xmax - xmin) / res)), int(round((ymax - ymin) / res))
    tr = from_origin(xmin, ymax, res, res)
    lab = features.rasterize(((g, int(i)) for g, i in zip(crowns.geometry, crowns["treeID"])),
                             out_shape=(h, w), transform=tr, fill=0, dtype="int32")
    return lab, tr


def assign(x, y, lab, tr):
    """terra::cellFromXY convention: col = floor((x - xmin)/res), row = floor((ymax - y)/res)."""
    col = np.floor((x - tr.c) / tr.a).astype(np.int64)
    row = np.floor((y - tr.f) / tr.e).astype(np.int64)
    ok = (row >= 0) & (row < lab.shape[0]) & (col >= 0) & (col < lab.shape[1])
    tid = np.zeros(x.shape, dtype=np.int64)
    tid[ok] = lab[row[ok], col[ok]]
    return tid  # 0 = no crown


# ---------------------------------------------------------------- P95
def crown_p95(tid, zn, return_number, selected_ids, returns="all", min_point_height=1.3):
    """Per-crown P95 (R type 7) and n_points over returns >= min_point_height."""
    m = (tid > 0) & (zn >= min_point_height)
    if returns == "first":
        m &= return_number == 1
    elif returns != "all":
        raise ValueError("returns must be 'first' or 'all'")
    t, z = tid[m], zn[m]
    o = np.lexsort((z, t)); t, z = t[o], z[o]
    ids, start, cnt = np.unique(t, return_index=True, return_counts=True)
    rows = {int(i): (int(n), float(np.percentile(z[s:s + n], 95, method="linear")))
            for i, s, n in zip(ids, start, cnt)}
    sel = sorted(int(i) for i in selected_ids)
    return pd.DataFrame({"treeID": sel,
                         "n_points": [rows.get(i, (0, np.nan))[0] for i in sel],
                         "P95": [rows.get(i, (0, np.nan))[1] for i in sel]})


def run(las_paths, crowns_gpkg, dtm_path, window, buffer=20.0, returns="all",
        min_point_height=1.3, min_crown_height=3.0):
    """Full pipeline. Points are read over window + buffer so crowns crossing the window edge are complete."""
    x0, y0, s = window
    bbox = (x0 - buffer, y0 - buffer, x0 + s + buffer, y0 + s + buffer)
    pts = read_points(las_paths, bbox)
    zn = normalise(pts["x"], pts["y"], pts["z"], dtm_path, pts["z_scale"])
    crowns_all, sel = load_crowns(crowns_gpkg, window, min_crown_height)
    lab, tr = label_grid(crowns_all)
    tid = assign(pts["x"], pts["y"], lab, tr)
    df = crown_p95(tid, zn, pts["return_number"], sel["treeID"], returns, min_point_height)
    df = df.merge(sel[["treeID"]].assign(area_m2=sel.geometry.area.round(6).to_numpy()), on="treeID")
    return df, {"n_points_read": int(pts["x"].size), "bbox": bbox, "points": pts, "zn": zn, "tid": tid,
                "label": lab, "label_transform": tr}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--las", nargs="+", required=True)
    ap.add_argument("--crowns", required=True)
    ap.add_argument("--dtm", required=True)
    ap.add_argument("--window", nargs=3, type=float, required=True, metavar=("X0", "Y0", "SIZE"))
    ap.add_argument("--buffer", type=float, default=20.0)
    ap.add_argument("--returns", choices=["all", "first"], default="all")
    ap.add_argument("--min-point-height", type=float, default=1.3)
    ap.add_argument("--min-crown-height", type=float, default=3.0)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    df, info = run(a.las, a.crowns, a.dtm, tuple(a.window), a.buffer, a.returns,
                   a.min_point_height, a.min_crown_height)
    df.to_csv(a.out, index=False)
    print(f"points read: {info['n_points_read']}; crowns: {len(df)}; undefined P95: {int(df['P95'].isna().sum())}")


if __name__ == "__main__":
    main()
