"""Hash every source input listed in config.ini. Usage: python scripts/hash_inputs.py before|after
Writes logs/input_hashes.csv (stage, file, path, sha256, expected, matches_expected, size_bytes).
'after' appends rows and compares against the 'before' rows; exit code 1 on any change (gate G1)."""
import csv
import sys
import planA_config as C
import pilot_lib as L


def inputs():
    items = [(f, f.name) for f in C.las_files()]
    items.append((C.p("dtm"), C.p("dtm").name))
    for w in C.windows().values():
        items.append((w["crowns"], w["crowns"].name))
    items.append((C.p("registry"), C.p("registry").name))
    return items


def main(stage):
    exp = C.CFG["expected_sha256"]
    out = C.p("logs") / "input_hashes.csv"
    rows = []
    for pth, name in inputs():
        h = L.sha256(pth)
        e = exp.get(name, "")
        rows.append(dict(stage=stage, file=name, path=str(pth), sha256=h, expected=e,
                         matches_expected="" if not e else str(h == e), size_bytes=pth.stat().st_size))
        print(stage, rows[-1]["matches_expected"] or "-", h[:16], name)
    new = not out.exists()
    if stage == "before" and not new:
        raise SystemExit(f"{out} already has rows; refusing to overwrite the 'before' record")
    with open(out, "a", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        if new:
            w.writeheader()
        w.writerows(rows)
    bad = [r["file"] for r in rows if r["matches_expected"] == "False"]
    if bad:
        print("MISMATCH vs expected:", bad)
    if stage == "after":
        before = {r["path"]: r["sha256"] for r in csv.DictReader(open(out)) if r["stage"] == "before"}
        changed = [r["path"] for r in rows if before.get(r["path"]) != r["sha256"]]
        print("G1 changed since before:", changed or "NONE")
        sys.exit(1 if changed else 0)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main(sys.argv[1])
