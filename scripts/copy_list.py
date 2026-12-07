"""Write COPY_LIST.md: every source file read (from logs/files_read.txt), full path and size, plus the total size of
05_PlanA. Run last. Overwrites only COPY_LIST.md (its own output)."""
import datetime as dt
import planA_config as C

ROOT = C.ROOT
how_txt = {"FULL": "read in full", "PART": "read in part (head)", "GREP": "searched with grep",
           "DATA": "read as data (points / raster / vector; hashed)", "SCAN": "grep-scanned for path strings"}
rows = []
for line in (C.p("logs") / "files_read.txt").read_text(encoding="utf-8").splitlines():
    if not line.strip() or line.startswith("#"):
        continue
    parts = [s.strip() for s in line.split("|")]
    how, rel = parts[0], parts[1]
    if how == "SCAN":
        exts = tuple(parts[2].split(","))
        for f in sorted(C.path(rel).rglob("*")):
            if f.is_file() and f.suffix in exts:
                rows.append((how_txt[how], str(f), f.stat().st_size))
    else:
        f = C.path(rel)
        rows.append((how_txt[how], str(f), f.stat().st_size))
tot_src = sum(r[2] for r in rows)
out = ROOT / "COPY_LIST.md"
files = [f for f in ROOT.rglob("*") if f.is_file() and f != out]
tot = sum(f.stat().st_size for f in files)
s = (f"# COPY_LIST: source files read for the Plan A benchmark\n\n"
     f"Written by `scripts/copy_list.py` on {dt.datetime.now():%Y-%m-%d %H:%M} from `logs/files_read.txt`. "
     f"Nothing outside `05_PlanA` was written, moved or deleted. Source files were read only; the ones the build "
     f"needs are copied into `benchmark/` (crowns subset, DTM) or read through `config.ini`.\n\n"
     f"- **Source files read:** {len(rows)}, total {tot_src:,} bytes ({tot_src / 1e9:.3f} GB).\n"
     f"- **Total size of 05_PlanA:** {tot:,} bytes ({tot / 1e9:.3f} GB) in {len(files)} files, not counting this file.\n\n"
     "| How read | Full path | Size (bytes) |\n|---|---|---|\n"
     + "".join(f"| {h} | `{p}` | {n:,} |\n" for h, p, n in rows))
out.write_text(s, encoding="utf-8")
print(f"{len(rows)} source files, {tot_src:,} bytes; 05_PlanA {tot:,} bytes in {len(files)} files")
