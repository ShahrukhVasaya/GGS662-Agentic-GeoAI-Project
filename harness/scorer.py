"""Scorer for the Plan A crown-change benchmark (DEV window, cross-validated by dev_fold).

Primary score: mean of the three per-class recalls (NONE, LOSS, GROWTH). Cross-validation: for each dev_fold k,
a fresh method is fit on the crowns of the other three folds and scored on fold k. Reported: the mean of the four
fold scores and the four fold values.

Secondary tables use the pooled out-of-fold predictions (each crown predicted by the model that did not see it):
per-class recall; share of NONE crowns called changed; recall by true_change_pct bin, by crown area class and by
epoch1 return-count bin. Crown area comes from the crown outline; the epoch1 return count is the number of epoch1
returns >= 1.3 m in the crown, computed from the pair (equal to truth n_returns_epoch1).

Coverage (used for DENSITY_LINE): a crown is covered when it has at least one epoch1 return >= 1.3 m.

truth: DataFrame with columns treeID, variant, true_class, true_change_pct, dev_fold.
"""
from __future__ import annotations

from fractions import Fraction

import numpy as np
import pandas as pd

from method import CLASSES, crown_p95

FOLDS = (1, 2, 3, 4)
AREA_BINS = [(0, 10, "<10"), (10, 20, "10-20"), (20, 50, "20-50"), (50, np.inf, ">=50")]
RET_BINS = [(0, 10, "<10"), (10, 20, "10-19"), (20, 50, "20-49"), (50, 100, "50-99"), (100, np.inf, ">=100")]


def change_bin(cls, pct):
    if cls == "NONE":
        return "NONE 0"
    if cls == "LOSS":
        return "LOSS <=-50" if pct <= -50 else ("LOSS (-50,-30]" if pct <= -30 else "LOSS >-30")
    return "GROWTH <7.5" if pct < 7.5 else ("GROWTH [7.5,15)" if pct < 15 else "GROWTH >=15")


CHANGE_BIN_ORDER = ["LOSS <=-50", "LOSS (-50,-30]", "LOSS >-30", "NONE 0", "GROWTH <7.5", "GROWTH [7.5,15)",
                    "GROWTH >=15"]


def _bin(v, bins):
    for lo, hi, lab in bins:
        if lo <= v < hi:
            return lab
    raise ValueError(v)


def crown_info(pair):
    """treeID, area_m2 (outline), n_epoch1 (epoch1 returns >= 1.3 m in crown), covered, area/returns classes."""
    c = pair["crowns"]
    ids = c["treeID"].astype(int).to_numpy()
    n1 = crown_p95(pair["epoch1"], ids)["n"]
    df = pd.DataFrame({"treeID": ids, "area_m2": c.geometry.area.to_numpy()}).set_index("treeID")
    df["n_epoch1"] = n1.reindex(df.index).astype(int)
    df["covered"] = df["n_epoch1"] >= 1
    df["area_class"] = [_bin(a, AREA_BINS) for a in df["area_m2"]]
    df["returns_bin"] = [_bin(n, RET_BINS) for n in df["n_epoch1"]]
    return df


def recalls(y_true, y_pred, exact=False):
    """{class: (hits, n, recall)}; recall is a Fraction when exact=True."""
    y_true = np.asarray(y_true, dtype=object); y_pred = np.asarray(y_pred, dtype=object)
    out = {}
    for c in CLASSES:
        m = y_true == c
        n = int(m.sum()); h = int((y_pred[m] == c).sum())
        r = (Fraction(h, n) if exact else h / n) if n else float("nan")
        out[c] = (h, n, r)
    return out


def primary(y_true, y_pred, exact=False):
    r = recalls(y_true, y_pred, exact)
    vals = [r[c][2] for c in CLASSES]
    return sum(vals) / 3 if exact else float(np.mean(vals))


def _check_pred(pred, ids):
    pred = pd.Series(pred)
    pred.index = pred.index.astype(int)
    missing = set(int(i) for i in ids) - set(pred.index)
    if missing:
        raise ValueError(f"prediction missing {len(missing)} crowns")
    bad = set(pred.loc[list(ids)]) - set(CLASSES)
    if bad:
        raise ValueError(f"invalid labels {bad}")
    return pred


def cross_validate(make_method, pair, truth, subset=None, exact=False):
    """make_method(): returns a new, unfitted method. subset: optional set of treeIDs to score (others not scored).
    Returns dict(fold_scores, mean, oof DataFrame[treeID, dev_fold, true_class, pred], fold_params)."""
    t = truth[truth["variant"] == pair["variant"]].copy()
    cols = ["treeID", "variant", "true_class", "true_change_pct", "dev_fold"]
    t = t[cols]
    ids_all = pair["crowns"]["treeID"].astype(int).to_numpy()
    if set(t["treeID"]) != set(ids_all):
        raise ValueError("truth crowns differ from pair crowns")
    fold_scores, oof, params = [], [], []
    for k in FOLDS:
        train = t[t["dev_fold"] != k].reset_index(drop=True)
        test = t[t["dev_fold"] == k]
        m = make_method()
        m.fit([pair], train.copy())
        pred = _check_pred(m.predict(pair), ids_all)
        if subset is not None:
            test = test[test["treeID"].isin(subset)]
        yp = pred.loc[test["treeID"]].to_numpy()
        fold_scores.append(primary(test["true_class"].to_numpy(), yp, exact))
        oof.append(pd.DataFrame({"treeID": test["treeID"].to_numpy(), "dev_fold": k,
                                 "true_class": test["true_class"].to_numpy(),
                                 "true_change_pct": test["true_change_pct"].to_numpy(), "pred": yp}))
        params.append({a: getattr(m, a) for a in ("loss_thr", "growth_thr", "train_score") if hasattr(m, a)})
    mean = sum(fold_scores) / len(fold_scores) if exact else float(np.mean(fold_scores))
    return {"fold_scores": fold_scores, "mean": mean, "oof": pd.concat(oof, ignore_index=True),
            "fold_params": params}


def breakdown_rows(oof, info):
    """Long-format rows: metric, group, class, hits, n, value (pooled out-of-fold)."""
    d = oof.merge(info, left_on="treeID", right_index=True, how="left")
    rows = []
    r = recalls(d["true_class"], d["pred"])
    for c in CLASSES:
        rows.append(("recall", "all", c, *r[c]))
    rows.append(("pooled_primary", "all", "mean3", np.nan, np.nan, float(np.mean([r[c][2] for c in CLASSES]))))
    nn = d[d["true_class"] == "NONE"]
    ch = int((nn["pred"] != "NONE").sum())
    rows.append(("none_called_changed", "all", "NONE", ch, len(nn), ch / len(nn) if len(nn) else np.nan))
    d["change_bin"] = [change_bin(c, p) for c, p in zip(d["true_class"], d["true_change_pct"])]
    for b in CHANGE_BIN_ORDER:
        s = d[d["change_bin"] == b]
        h = int((s["pred"] == s["true_class"]).sum())
        rows.append(("recall_by_change_bin", b, b.split()[0], h, len(s), h / len(s) if len(s) else np.nan))
    for col, bins, metric in (("area_class", AREA_BINS, "area_class"), ("returns_bin", RET_BINS, "returns_bin")):
        for _, _, lab in bins:
            s = d[d[col] == lab]
            rr = recalls(s["true_class"], s["pred"])
            for c in CLASSES:
                rows.append((f"recall_by_{metric}", lab, c, *rr[c]))
            vals = [rr[c][2] for c in CLASSES]
            rows.append((f"recall_by_{metric}", lab, "mean3", np.nan, len(s),
                         float(np.mean(vals)) if all(np.isfinite(vals)) else np.nan))
            sn = s[s["true_class"] == "NONE"]
            h = int((sn["pred"] != "NONE").sum())
            rows.append((f"none_called_changed_by_{metric}", lab, "NONE", h, len(sn), h / len(sn) if len(sn) else np.nan))
    return pd.DataFrame(rows, columns=["metric", "group", "class", "hits", "n", "value"])


def evaluate(make_method, pair, truth, info=None):
    """Full evaluation of one method on one pair. Adds covered-only scoring (coverage = >= 1 epoch1 return >= 1.3 m)."""
    info = crown_info(pair) if info is None else info
    cv = cross_validate(make_method, pair, truth)
    covered = set(info.index[info["covered"]])
    cvc = cross_validate(make_method, pair, truth, subset=covered)
    return {"cv": cv, "cv_covered": cvc, "coverage": float(info["covered"].mean()),
            "n_covered": int(info["covered"].sum()), "n_crowns": int(len(info)),
            "breakdown": breakdown_rows(cv["oof"], info),
            "breakdown_covered": breakdown_rows(cvc["oof"], info)}
