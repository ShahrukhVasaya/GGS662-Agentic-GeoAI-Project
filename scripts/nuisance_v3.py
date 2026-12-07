"""Benchmark version 3: per-crown common height scale (nuisance) applied to BOTH epochs.
hag' = round(hag * u[crown] / z_scale) * z_scale for every point assigned to an analysed crown; other points unchanged.
hag is the crown_p95.normalise output (already quantised to the LAS Z scale). u comes from key_v3/nuisance.csv."""
import numpy as np


def scale_hag(hag, crown_id, u_by_crown, z_scale):
    """u_by_crown: dict treeID -> u. Points whose crown_id is not a key (incl. 0) are returned unchanged."""
    ids = np.fromiter(u_by_crown.keys(), dtype=np.int64)
    us = np.fromiter(u_by_crown.values(), dtype=np.float64)
    o = np.argsort(ids); ids, us = ids[o], us[o]
    pos = np.searchsorted(ids, crown_id)
    pos = np.clip(pos, 0, len(ids) - 1)
    hit = ids[pos] == crown_id
    out = hag.astype(np.float64).copy()
    out[hit] = np.round(hag[hit] * us[pos[hit]] / z_scale) * z_scale
    return out
