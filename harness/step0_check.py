"""Step 0 / gate H0: load DEV/DENSITY and key/truth.csv through config.ini; compare counts and SHA-256 of the
DEV pair files with logs/build_summary.json. Only DEV files are opened.
Run from anywhere:  python -B harness/step0_check.py   -> writes results/step0.json"""
import hashlib
import json
import sys

import loader as L

C = L.C
OUT = L.ROOT / "results"; OUT.mkdir(exist_ok=True)


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    wid = L.dev_window()
    summ = json.load(open(C.p("logs") / "build_summary.json"))
    res = {"window": wid, "checks": []}
    ok_all = True

    def check(name, got, exp):
        nonlocal ok_all
        ok = got == exp
        ok_all &= ok
        res["checks"].append({"check": name, "got": got, "expected": exp, "ok": ok})
        print(f"{'OK  ' if ok else 'FAIL'} {name}: got {got} expected {exp}")

    pair = L.load_pair(wid, "DENSITY")
    check("DEV/DENSITY epoch1 points", int(pair["epoch1"]["x"].size), 708963)
    check("DEV/DENSITY epoch2 points", int(pair["epoch2"]["x"].size), 7089630)
    t = L.load_truth(wid, "DENSITY")
    check("truth rows DEV/DENSITY", int(len(t)), 1951)
    check("truth crowns == pair crowns", sorted(t["treeID"].tolist()) == pair["crowns"]["treeID"].tolist(), True)
    for v in ("DENSITY", "DENSITY_LINE"):
        d = L.pair_dir(wid, v)
        sv = summ[wid]["variants"][v]
        for f, k in (("epoch1.laz", "epoch1_sha256"), ("epoch2.laz", "epoch2_sha256"),
                     ("crowns.gpkg", "crowns_sha256"), ("dtm.tif", "dtm_sha256")):
            check(f"sha256 {v}/{f}", sha256(d / f), sv[k])
    res["H0"] = "PASS" if ok_all else "FAIL"
    print("H0", res["H0"])
    json.dump(res, open(OUT / "step0.json", "w"), indent=1)
    sys.exit(0 if ok_all else 1)


if __name__ == "__main__":
    main()
