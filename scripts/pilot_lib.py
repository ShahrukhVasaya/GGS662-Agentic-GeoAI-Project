"""Shared helpers, copied from 02_Pilot/pilot_lib.py (original kept verbatim as pilot_lib_ORIGINAL_REFERENCE.txt).

Changes from the pilot copy, and nothing else:
  * the hard-coded source paths (FR, LAS), WINDOW, BBOX, AREA_BUF and A5_N_BUFFERED constants are removed;
    paths now come from config.ini via planA_config, and the window/bbox are arguments;
  * the neutral header text says "GGS662 PLANA" instead of "GGS662 PILOT";
  * bbox_of() helper added.
read_full, read_laz, thin_indices, neutral_header, write_laz and sha256 are otherwise unchanged."""
import copy
import datetime as dt
import hashlib
import uuid
from pathlib import Path

import numpy as np
import laspy
from laspy.vlrs.vlrlist import VLRList

NEUTRAL_SYSTEM_ID = "GGS662 PLANA"
NEUTRAL_SOFTWARE = "GGS662 PLANA"
NEUTRAL_DATE = dt.date(2026, 11, 25)


def bbox_of(x0, y0, size, buffer):
    return (x0 - buffer, y0 - buffer, x0 + size + buffer, y0 + size + buffer)


def read_full(paths, bbox):
    """All point records (every dimension, raw integers) with bbox x/y half-open, in registry file order."""
    xmin, ymin, xmax, ymax = bbox
    arrs, hdr = [], None
    for p in paths:
        with laspy.open(p) as r:
            h = r.header
            if h.maxs[0] < xmin or h.mins[0] >= xmax or h.maxs[1] < ymin or h.mins[1] >= ymax:
                continue
            if hdr is None:
                hdr = h
            elif not (np.allclose(h.scales, hdr.scales) and np.allclose(h.offsets, hdr.offsets)):
                raise ValueError("scale/offset differ between fragments")
            for c in r.chunk_iterator(5_000_000):
                x = np.asarray(c.x); y = np.asarray(c.y)
                m = (x >= xmin) & (x < xmax) & (y >= ymin) & (y < ymax)
                if m.any():
                    arrs.append(c.array[m].copy())
    return np.concatenate(arrs), hdr


def read_laz(path):
    las = laspy.read(path)
    return las.points.array.copy(), las.header


def thin_indices(n, k, seed):
    """A5 rule (individual-point random thinning without replacement, sorted indices); numpy RNG."""
    if k > n:
        raise ValueError("target exceeds available points")
    return np.sort(np.random.default_rng(seed).choice(n, size=k, replace=False))


def neutral_header(src_header):
    h = copy.deepcopy(src_header)
    h.system_identifier = NEUTRAL_SYSTEM_ID
    h.generating_software = NEUTRAL_SOFTWARE
    h.creation_date = NEUTRAL_DATE
    h.file_source_id = 0
    h.uuid = uuid.UUID(int=0)
    keep = [v for v in h.vlrs if type(v).__name__ in ("ExtraBytesVlr", "WktCoordinateSystemVlr")]
    h.vlrs = VLRList(keep)
    h.evlrs = None
    return h


def write_laz(array, src_header, path):
    h = neutral_header(src_header)
    rec = laspy.ScaleAwarePointRecord(array, h.point_format, h.scales, h.offsets)
    las = laspy.LasData(h, points=rec)
    las.update_header()
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    las.write(str(path), do_compress=True, laz_backend=laspy.LazBackend.Lazrs)
    return sha256(path)


def sha256(p):
    hh = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            hh.update(b)
    return hh.hexdigest()
