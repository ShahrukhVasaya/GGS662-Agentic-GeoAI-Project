"""Block 4a step 7: test the logic of final/run_locked_once.py on DEV only. run_locked_once.py itself is NOT run,
imported or copied here; this tests harness/locked_lib.py, which it calls.
Run:  run_py.bat -B harness/test_locked_logic_dev.py      (after rescore_dev_final.py)
Tests:
 1. locked_lib._load_pair_any(DEV, v) returns exactly loader.load_pair(DEV, v, "v4"); _load_truth_any likewise.
 2. For every method run_locked_once.py scores: fit on DEV folds 1-3 with locked_lib.fit_predict_score and score DEV
    fold 4; the result must equal the fold-4 value of the cross-validated re-score (logs/block4a/rescore_parts),
    for all crowns and covered crowns, both variants.
 3. Guards: assert_go(final/) refuses now (no HUMAN_GO.txt); verify_hashes(final/) passes; verify_hashes on a scratch
    copy of the frozen files with one byte changed refuses. No HUMAN_GO.txt is created anywhere.
Writes results/locked_logic_test_dev.json. Reads no LOCKED file."""
import json
import shutil
import sys
import tempfile
from pathlib import Path

import numpy as np

import locked_lib as K
import loader as L
import scorer as S

PARTS = K.ROOT / "logs" / "block4a" / "rescore_parts"


def same_pair(a, b):
    ok = a["window"] == b["window"] and a["variant"] == b["variant"]
    for ep in ("epoch1", "epoch2"):
        ok &= all(np.array_equal(a[ep][k], b[ep][k]) and a[ep][k].dtype == b[ep][k].dtype for k in L.EPOCH_FIELDS)
    ok &= a["crowns"]["treeID"].tolist() == b["crowns"]["treeID"].tolist()
    ok &= bool(a["crowns"].geometry.geom_equals_exact(b["crowns"].geometry, 0).all())
    return bool(ok)


def main():
    res = {"loader_equal": {}, "fold4": [], "guards": {}}
    dev = L.dev_window(K.VERSION)
    pairs, truths = {}, {}
    for v in ("DENSITY", "DENSITY_LINE"):
        pairs[v] = L.load_pair(dev, v, K.VERSION)          # kept alive for the whole run (id(pair) caches)
        truths[v] = L.load_truth(dev, v, K.VERSION)
        p2 = K._load_pair_any(dev, v)
        t2 = K._load_truth_any(dev, v)
        res["loader_equal"][v] = {"pair": same_pair(pairs[v], p2),
                                  "truth": bool(truths[v][K.TRUTH_COLS].equals(t2[K.TRUTH_COLS]))}
        del p2
    print("loader equal:", res["loader_equal"], flush=True)
    for key in K.METHOD_KEYS:
        M = K.load_method(key)
        part = json.load(open(PARTS / f"{key.replace('+', 'plus')}.json"))
        for v in ("DENSITY", "DENSITY_LINE"):
            t = truths[v]
            info = S.crown_info(pairs[v])
            r = K.fit_predict_score(M, pairs[v], t[t["dev_fold"] != 4], pairs[v], t[t["dev_fold"] == 4], info)
            exp_all = part[f"{v}/all/folds"][3]; exp_cov = part[f"{v}/covered/folds"][3]
            row = {"method": K.LABEL.get(key, key), "variant": v, "fold4_all": r["all"]["primary"],
                   "cv_fold4_all": exp_all, "fold4_covered": r["covered"]["primary"], "cv_fold4_covered": exp_cov,
                   "equal": r["all"]["primary"] == exp_all and r["covered"]["primary"] == exp_cov}
            res["fold4"].append(row)
            print(row, flush=True)
    # guards
    try:
        K.assert_go(K.FINAL); res["guards"]["assert_go_without_HUMAN_GO"] = "did NOT refuse"
    except SystemExit as e:
        res["guards"]["assert_go_without_HUMAN_GO"] = f"refused: {e}"
    res["guards"]["verify_hashes_real_final"] = sorted(K.verify_hashes(K.FINAL))
    with tempfile.TemporaryDirectory() as td:
        td = Path(td)
        shutil.copyfile(K.FINAL / "FREEZE.md", td / "FREEZE.md")
        for f in K.freeze_table(K.FINAL):
            (td / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(K.FINAL / f, td / f)
        b = bytearray((td / "method_frozen.py").read_bytes()); b[-1] ^= 1
        (td / "method_frozen.py").write_bytes(bytes(b))
        try:
            K.verify_hashes(td); res["guards"]["verify_hashes_tampered_copy"] = "did NOT refuse"
        except SystemExit as e:
            res["guards"]["verify_hashes_tampered_copy"] = f"refused: {str(e)[:120]}"
    res["all_pass"] = (all(x["pair"] and x["truth"] for x in res["loader_equal"].values())
                       and all(x["equal"] for x in res["fold4"])
                       and res["guards"]["assert_go_without_HUMAN_GO"].startswith("refused")
                       and res["guards"]["verify_hashes_tampered_copy"].startswith("refused"))
    print("guards:", res["guards"])
    print("ALL PASS:", res["all_pass"])
    json.dump(res, open(K.ROOT / "results" / "locked_logic_test_dev.json", "w"), indent=1, default=str)
    if not res["all_pass"]:
        sys.exit(1)


if __name__ == "__main__":
    main()
