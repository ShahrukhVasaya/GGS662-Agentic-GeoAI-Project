"""Gate V1 (Block 2b): SHA-256 of the seven source inputs named in config_v2.ini vs its [expected_sha256].
Run from anywhere:  python -B scripts/hash_sources_v2.py [stage]   -> logs/build_v2/source_hashes_<stage>.csv"""
import csv
import hashlib
import sys

import planA_config as C

C.CFG_FILE = C.ROOT / "config_v2.ini"
C.CFG = C.load()


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    stage = sys.argv[1] if len(sys.argv) > 1 else "before"
    exp = dict(C.CFG["expected_sha256"])
    files = list(C.las_files()) + [C.p("dtm")] + [w["crowns"] for w in C.windows().values()]
    out = C.p("logs"); out.mkdir(parents=True, exist_ok=True)
    dest = out / f"source_hashes_{stage}.csv"
    if dest.exists():
        raise SystemExit(f"{dest} exists; refusing to overwrite")
    ok = True; rows = []
    for f in files:
        got = sha256(f); e = exp.get(f.name)
        m = got == e; ok &= m
        rows.append([f.name, C.rel(f), got, e, m])
        print(f"{'OK  ' if m else 'FAIL'} {f.name} {got}")
    assert len(files) == 7 and set(exp) == {f.name for f in files}
    with open(dest, "w", newline="") as fh:
        w = csv.writer(fh); w.writerow(["file", "path_rel_05_PlanA", "sha256", "expected", "match"]); w.writerows(rows)
    print("V1", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
