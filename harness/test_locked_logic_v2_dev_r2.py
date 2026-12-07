"""r2 (Block 4b): copy of test_locked_logic_v2_dev.py with one fix: in run 2 the pass/fail bookkeeping put the
"..._untampered_..." checks (which must pass) into the must-refuse list, because "tampered" is a substring of
"untampered". Only that line and SELF_REL changed.
Block 4b step 3: test the logic of final/run_locked_once_v2.py on DEV only. run_locked_once_v2.py itself is NOT run.
Run:  harness\\run_py.bat -B harness/test_locked_logic_v2_dev.py RUN_NAME      (outputs: logs/block4b/RUN_NAME/)

Tests:
 1. locked_lib_v2._load_pair_any(DEV, v) returns exactly loader.load_pair(DEV, v, "v4"); _load_truth_any returns
    exactly loader.load_truth(DEV, v, "v4"). The harness loader's nuisance/load_truth are replaced here by DEV-only
    line readers (they read key files whole), as in the PC migration check.
 2. The same code path as run_locked_once_v2.py (locked_lib_v2.run_all -> build_outputs -> write_outputs), with
    fit = DEV folds 1-3 and target = DEV fold 4, for all 8 methods and both variants:
      a. every score equals the fold-4 value in results/dev_final_table.csv exactly (all crowns and covered crowns);
      b. the prediction file written here equals the fold-4 rows of results/oof_predictions_dev_final.csv
         (treeID set, predicted class, true class, true change percent; subset all, and covered rows vs subset covered).
 3. Guards (nothing is created in final/, no HUMAN_GO.txt anywhere):
      assert_go refuses (no HUMAN_GO.txt);
      with the DEV window's role reported as LOCKED, _load_pair_any, _load_truth_any, nuisance_any and locked_window
      all refuse before reading anything;
      verify_hashes, verify_harness_hashes, verify_identical pass on the real folders;
      on scratch copies: one changed byte in a frozen file, in a harness file, in FREEZE.md, or in a frozen import copy
      of baselines.py is refused;
      verify_loaded_modules passes after all 8 methods are loaded (this test file is the only extra module allowed).
Reads no LOCKED file and names no LOCKED window."""
import io
import json
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

import locked_lib_v2 as K
import loader as L

ROOT = K.ROOT
SELF_REL = "harness/test_locked_logic_v2_dev_r2.py"
VARIANTS = ("DENSITY", "DENSITY_LINE")


def patch_loader_dev_only():
    dev = L.dev_window(K.VERSION)

    def nuisance(window):
        if window != dev:
            raise PermissionError("test: DEV only")
        n = K._window_csv(L.KEY_V3 / "nuisance.csv", dev)
        n = n[n["window_id"] == window]
        return dict(zip(n["treeID"].astype(int), n["u"].astype(float)))

    def load_truth(window, variant=None, version="v1"):
        if window != dev or version != "v4":
            raise PermissionError("test: DEV v4 only")
        t = K._window_csv(L.KEY_V4 / "truth.csv", dev)
        t = t[t["window_id"] == window]
        if variant is not None:
            t = t[t["variant"] == variant]
        t = t.rename(columns={"crown_id": "treeID"}).reset_index(drop=True)
        t["dev_fold"] = t["dev_fold"].astype(int)
        return t

    L.nuisance = nuisance
    L.load_truth = load_truth


def same_pair(a, b):
    ok = a["window"] == b["window"] and a["variant"] == b["variant"]
    for ep in ("epoch1", "epoch2"):
        ok &= all(np.array_equal(a[ep][k], b[ep][k]) and a[ep][k].dtype == b[ep][k].dtype for k in L.EPOCH_FIELDS)
    ok &= a["crowns"]["treeID"].tolist() == b["crowns"]["treeID"].tolist()
    ok &= bool(a["crowns"].geometry.geom_equals_exact(b["crowns"].geometry, 0).all())
    return bool(ok)


def refuses(fn, *a, **kw):
    try:
        fn(*a, **kw)
        return "did NOT refuse"
    except SystemExit as e:
        return f"refused: {str(e)[:160]}"


def copy_tree_files(rels, dst_root):
    for r in rels:
        (dst_root / r).parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / r, dst_root / r)


def flip(p):
    b = bytearray(p.read_bytes()); b[-1] ^= 1; p.write_bytes(bytes(b))


def main():
    out = ROOT / "logs" / "block4b" / sys.argv[1]
    if out.exists():
        raise SystemExit(f"{out} exists; refusing to overwrite")
    out.mkdir(parents=True)
    patch_loader_dev_only()
    has_fh = (K.FINAL / "FREEZE_HARNESS.md").exists()
    res = {"freeze_harness_present": has_fh, "loader_equal": {}, "fold4": [], "predictions": [], "guards": {}}
    dev = L.dev_window(K.VERSION)

    # 1. loaders
    pairs, truths = {}, {}
    for v in VARIANTS:
        pairs[v] = K._load_pair_any(dev, v)                # kept alive for the whole run (id(pair) caches)
        truths[v] = K._load_truth_any(dev, v)
        ref_p = L.load_pair(dev, v, K.VERSION); ref_t = L.load_truth(dev, v, K.VERSION)
        res["loader_equal"][v] = {"pair": same_pair(pairs[v], ref_p),
                                  "truth": bool(truths[v][K.TRUTH_COLS].equals(ref_t[K.TRUTH_COLS]))}
        del ref_p
    print("loader equal:", res["loader_equal"], flush=True)

    # 2. same path as run_locked_once_v2.py, fit folds 1-3, target fold 4
    methods = {k: K.load_method(k) for k in K.METHOD_KEYS}
    res["guards"]["verify_loaded_modules"] = (refuses(K.verify_loaded_modules, K.FINAL, (SELF_REL,))
                                              if has_fh else "skipped: FREEZE_HARNESS.md absent")
    fit_t = {v: truths[v][truths[v]["dev_fold"] != 4] for v in VARIANTS}
    tgt_t = {v: truths[v][truths[v]["dev_fold"] == 4] for v in VARIANTS}
    results = K.run_all(methods, pairs, fit_t, pairs, tgt_t)
    table, preds, scores = K.build_outputs(results)
    summary = {"test": "DEV fold 4 (fit folds 1-3)", "package_versions": K.package_versions(), "scores": scores}
    K.write_outputs(table, preds, summary, out / "test_table.csv", out / "test_predictions.csv", out / "test_summary.json")

    lap_t = pd.read_csv(ROOT / "results" / "dev_final_table.csv")
    lap_o = pd.read_csv(ROOT / "results" / "oof_predictions_dev_final.csv")
    written = pd.read_csv(out / "test_predictions.csv")       # compare what was written, not the in-memory frame
    for key, v, r in results:
        label = K.LABEL.get(key, key)
        exp = {}
        for sub in ("all", "covered"):
            s = lap_t[(lap_t.method == label) & (lap_t.variant == v) & (lap_t.subset == sub) &
                      (lap_t.metric == "primary_fold") & (lap_t.group == "fold4")]
            assert len(s) == 1
            exp[sub] = float(s["value"].iloc[0])
        row = {"method": label, "variant": v, "fold4_all": r["all"]["primary"], "cv_fold4_all": exp["all"],
               "fold4_covered": r["covered"]["primary"], "cv_fold4_covered": exp["covered"],
               "equal": r["all"]["primary"] == exp["all"] and r["covered"]["primary"] == exp["covered"]}
        res["fold4"].append(row)
        print(row, flush=True)
        w = written[(written.method == label) & (written.variant == v)]
        pr = {"method": label, "variant": v}
        for sub, ww in (("all", w), ("covered", w[w["covered"]])):
            o = lap_o[(lap_o.method == label) & (lap_o.variant == v) & (lap_o.subset == sub) & (lap_o.dev_fold == 4)]
            j = ww.merge(o, on="treeID", how="outer", indicator=True)
            both = j[j["_merge"] == "both"]
            pr[f"{sub}_rows_written"] = int(len(ww)); pr[f"{sub}_rows_oof_fold4"] = int(len(o))
            pr[f"{sub}_unmatched"] = int((j["_merge"] != "both").sum())
            pr[f"{sub}_pred_diff"] = int((both["predicted_class"] != both["pred"]).sum())
            pr[f"{sub}_true_class_diff"] = int((both["true_class_x"] != both["true_class_y"]).sum())
            pr[f"{sub}_true_pct_diff"] = int((both["true_change_pct_x"] != both["true_change_pct_y"]).sum())
        pr["equal"] = all(pr[f"{s}_{k}"] == 0 for s in ("all", "covered")
                          for k in ("unmatched", "pred_diff", "true_class_diff", "true_pct_diff"))
        res["predictions"].append(pr)
    res["predictions_columns"] = list(written.columns)

    # 3. guards
    g = res["guards"]
    g["assert_go_without_HUMAN_GO"] = refuses(K.assert_go, K.FINAL)
    real_wi = L.window_info

    def fake_wi(window, version="v1"):
        d = real_wi(window, version)
        if window == dev:
            d = dict(d, role="LOCKED")
        return d
    L.window_info = fake_wi
    try:
        g["low_level_pair_loader_nonDEV"] = refuses(K._load_pair_any, dev, "DENSITY")
        g["low_level_truth_loader_nonDEV"] = refuses(K._load_truth_any, dev, "DENSITY")
        g["low_level_nuisance_nonDEV"] = refuses(K.nuisance_any, dev)
    finally:
        L.window_info = real_wi
    g["locked_window_without_HUMAN_GO"] = refuses(K.locked_window)
    g["verify_hashes_real"] = refuses(K.verify_hashes, K.FINAL)
    g["verify_identical_real"] = refuses(K.verify_identical, ROOT)
    frozen = [f"final/{f}" for f in K.freeze_table(K.FINAL)] + ["final/FREEZE.md"]
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        copy_tree_files(frozen, td)
        flip(td / "final" / "method_frozen.py")
        g["verify_hashes_tampered_frozen"] = refuses(K.verify_hashes, td / "final")
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        copy_tree_files(frozen, td)
        flip(td / "final" / "secondary_imports" / "baselines.py")
        copy_tree_files(["harness/method.py", "harness/baselines.py"], td)
        g["verify_identical_tampered_copy"] = refuses(K.verify_identical, td)
    if has_fh:
        hrels = list(K.harness_table(K.FINAL)) + ["final/FREEZE_HARNESS.md"]
        g["verify_harness_hashes_real"] = refuses(K.verify_harness_hashes, K.FINAL)
        for name, target in (("harness_file", "harness/scorer.py"), ("FREEZE_md", "final/FREEZE.md"),
                             ("run_script", "final/run_locked_once_v2.py")):
            with tempfile.TemporaryDirectory() as td:
                td = Path(td)
                copy_tree_files(sorted(set(hrels + frozen)), td)
                g[f"verify_harness_hashes_scratch_untampered_{name}"] = refuses(K.verify_harness_hashes, td / "final", td)
                flip(td / target)
                g[f"verify_harness_hashes_tampered_{name}"] = refuses(K.verify_harness_hashes, td / "final", td)
    else:
        g["verify_harness_hashes_real"] = "skipped: FREEZE_HARNESS.md absent"
    for name in ("HUMAN_GO.txt", "LOCKED_STARTED.txt", "LOCKED_DONE.txt"):
        g[f"final_{name}_exists"] = (K.FINAL / name).exists()

    must_refuse = [k for k in g if ("tampered" in k and "untampered" not in k) or "nonDEV" in k or "without_HUMAN_GO" in k]
    must_pass = [k for k in g if k.endswith("_real") or "untampered" in k or k == "verify_loaded_modules"]
    res["all_pass_logic"] = (all(x["pair"] and x["truth"] for x in res["loader_equal"].values())
                             and all(x["equal"] for x in res["fold4"]) and all(x["equal"] for x in res["predictions"])
                             and all(g[k].startswith("refused") for k in must_refuse)
                             and all(g[k] == "did NOT refuse" for k in must_pass if not g[k].startswith("skipped"))
                             and not any(g[f"final_{n}_exists"] for n in ("HUMAN_GO.txt", "LOCKED_STARTED.txt", "LOCKED_DONE.txt")))
    res["all_pass"] = res["all_pass_logic"] and has_fh
    print("guards:", json.dumps(g, indent=1))
    print("ALL PASS (logic):", res["all_pass_logic"], "| FREEZE_HARNESS checked:", has_fh, "| ALL PASS:", res["all_pass"])
    with open(out / "test_result.json", "x", encoding="utf-8") as f:
        json.dump(res, f, indent=1, default=str)
    if not res["all_pass_logic"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
