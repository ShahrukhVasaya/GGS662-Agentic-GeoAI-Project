"""Step 2: for every candidate window in config.ini, measure what exists: full-density points (buffered and window),
flight lines, crowns (treetop in window and >= min crown height), DTM coverage of the buffered box.
Also reports the 1:10 density pair that fits (epoch1 + epoch2 drawn disjointly). Writes logs/inventory.json."""
import json
import numpy as np
import geopandas as gpd
import rasterio
import rasterio.windows
import planA_config as C
import pilot_lib as L

prm = C.CFG["params"]
BUF = float(prm["buffer_m"]); D1 = float(prm["density_epoch1"]); D2 = float(prm["density_epoch2"])
MINCH = float(prm["min_crown_height"])
out = {}
for wid, w in C.windows().items():
    bbox = L.bbox_of(w["x0"], w["y0"], w["size"], BUF)
    area = (bbox[2] - bbox[0]) * (bbox[3] - bbox[1])
    full, hdr = L.read_full(C.las_files(), bbox)
    x = full["X"] * hdr.scales[0] + hdr.offsets[0]; y = full["Y"] * hdr.scales[1] + hdr.offsets[1]
    inw = (x >= w["x0"]) & (x < w["x0"] + w["size"]) & (y >= w["y0"]) & (y < w["y0"] + w["size"])
    ids, cnt = np.unique(full["point_source_id"], return_counts=True)
    idw, cntw = np.unique(full["point_source_id"][inw], return_counts=True)
    tt = gpd.read_file(w["crowns"], layer="treetops"); cr = gpd.read_file(w["crowns"], layer="crowns")
    tx, ty = tt.geometry.x.to_numpy(), tt.geometry.y.to_numpy()
    sel = (tx >= w["x0"]) & (tx < w["x0"] + w["size"]) & (ty >= w["y0"]) & (ty < w["y0"] + w["size"]) & (tt["height"] >= MINCH)
    with rasterio.open(C.p("dtm")) as d:
        b = d.bounds
        # window from the geotransform by hand (rasterio.windows.from_bounds calls numpy.linalg, which crashes in
        # this environment: Windows fatal exception 0xc06d007f, see logs/failed/inventory_run3_FAIL_*.log)
        t = d.transform
        c0, c1 = int(np.floor((bbox[0] - t.c) / t.a)), int(np.ceil((bbox[2] - t.c) / t.a))
        r0, r1 = int(np.floor((bbox[3] - t.f) / t.e)), int(np.ceil((bbox[1] - t.f) / t.e))
        a = d.read(1, window=((r0, r1), (c0, c1)), masked=True)
        dtm_cover = bool(b.left <= bbox[0] and b.bottom <= bbox[1] and b.right >= bbox[2] and b.top >= bbox[3])
        dtm_na = int(np.ma.count_masked(a))
    N = len(full)
    k1, k2 = int(round(D1 * area)), int(round(D2 * area))
    fits = k1 + k2 <= N
    out[wid] = dict(site=w["site"], bbox_buffered=bbox, area_buffered_m2=area, n_full_buffered=int(N),
                    density_full_buffered=N / area, n_full_window=int(inw.sum()), density_full_window=float(inw.sum() / w["size"] ** 2),
                    flight_lines_buffered={int(i): int(c) for i, c in zip(ids, cnt)},
                    flight_lines_window={int(i): int(c) for i, c in zip(idw, cntw)},
                    crowns_polygons=int(len(cr)), treetops=int(len(tt)), crowns_selected=int(sel.sum()),
                    crowns_crs=str(cr.crs), dtm_covers_bbox=dtm_cover, dtm_na_cells_in_bbox=dtm_na,
                    k1_nominal=k1, k2_nominal=k2, nominal_1to10_fits_disjoint=bool(fits),
                    z_scale=float(hdr.scales[2]), point_format=int(hdr.point_format.id), las_version=str(hdr.version))
    print(wid, json.dumps(out[wid], indent=1))
(C.p("logs") / "inventory.json").write_text(json.dumps(out, indent=1))
