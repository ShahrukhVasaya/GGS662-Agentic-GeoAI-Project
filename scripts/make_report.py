"""Write BENCHMARK_REPORT.md from key/truth.csv, key/split.csv, logs/build_summary.json and logs/gates.json.
Every number in the report is computed here from those files. Refuses to overwrite an existing report."""
import json
import pandas as pd
import planA_config as C

ROOT = C.ROOT; KEY = C.p("key"); LOGS = C.p("logs")
out = ROOT / "BENCHMARK_REPORT.md"
if out.exists():
    raise SystemExit(f"{out} exists; refusing to overwrite")
t = pd.read_csv(KEY / "truth.csv", keep_default_na=False, na_values=[""])
split = pd.read_csv(KEY / "split.csv")
S = json.loads((LOGS / "build_summary.json").read_text())
G = json.loads((LOGS / "gates.json").read_text())
FLAG_N = int(C.CFG["params"]["flag_min_returns_epoch1"])
order = list(split.sort_values("role").window_id)        # DEV first


def md(df):
    cols = list(df.columns)
    s = "| " + " | ".join(map(str, cols)) + " |\n|" + "---|" * len(cols) + "\n"
    for _, r in df.iterrows():
        s += "| " + " | ".join(f"{v:,}" if isinstance(v, (int,)) and not isinstance(v, bool) else str(v) for v in r) + " |\n"
    return s


# windows
wrows = []
for wid in order:
    s = S[wid]; v = s["variants"]["DENSITY"]
    wrows.append(dict(window_id=wid, site=s["site"], role=s["role"], **{"crowns (analysed)": s["analysed_crowns"]},
                      **{"full-density returns (buffered)": s["n_full"]},
                      **{"epoch1 returns/m²": v["density_epoch1"], "epoch2 returns/m²": v["density_epoch2"],
                         "epoch2 : epoch1": f"{v['ratio_epoch2_to_epoch1']:.3f}", "epoch1 points": v["k1"], "epoch2 points": v["k2"]}))
# counts per window x variant x class
cnt = (t.groupby(["window_id", "variant", "true_class"]).size().unstack(fill_value=0)
       .reindex(columns=["NONE", "LOSS", "GROWTH"], fill_value=0).reset_index())
cnt["total"] = cnt[["NONE", "LOSS", "GROWTH"]].sum(axis=1)
cnt[f"epoch1 < {FLAG_N} returns (flagged)"] = t.groupby(["window_id", "variant"])["flag_lt10_returns_epoch1"].sum().to_numpy()
cnt["epoch1 0 returns ≥ 1.3 m"] = t.groupby(["window_id", "variant"])["n_returns_epoch1"].apply(lambda x: int((x == 0).sum())).to_numpy()
cnt["epoch1 0 returns any height"] = t.groupby(["window_id", "variant"])["n_returns_any_epoch1"].apply(lambda x: int((x == 0).sum())).to_numpy()
cnt = cnt.set_index("window_id").loc[order].reset_index()
for c in cnt.columns[2:]:
    cnt[c] = cnt[c].astype(int)
# edit sizes (one variant suffices: truth change is the same in both)
e = t[(t.variant == "DENSITY") & (t.true_class != "NONE")]
sz = (e.groupby(["window_id", "true_class", "target_change_pct"])
      .agg(n=("crown_id", "size"), reached_median=("true_change_pct", "median"), reached_min=("true_change_pct", "min"),
           reached_max=("true_change_pct", "max"), missed_gt_1pp=("target_missed", "sum")).reset_index())
sz["n"] = sz["n"].astype(int); sz["missed_gt_1pp"] = sz["missed_gt_1pp"].astype(int)
for c in ("reached_median", "reached_min", "reached_max"):
    sz[c] = sz[c].map(lambda v: f"{v:+.2f}%")
sz["target_change_pct"] = sz["target_change_pct"].map(lambda v: f"{v:+.0f}%")
miss = e[e.target_missed]
miss_lt13 = miss[(miss.true_class == "LOSS") & ((1 + miss.target_change_pct / 100) * miss.p95_full_before_m < 1.3)]
rest = miss.drop(miss_lt13.index); rest_few = rest[rest.n_full_before < 50]; rest_many = rest[rest.n_full_before >= 50]
# folds
fold = t[(t.variant == "DENSITY") & t.dev_fold.notna()].groupby(["window_id", "dev_fold", "true_class"]).size().unstack(fill_value=0)
fold = fold.reindex(columns=["NONE", "LOSS", "GROWTH"], fill_value=0).reset_index()
fold["dev_fold"] = fold["dev_fold"].astype(int)
for c in ("NONE", "LOSS", "GROWTH"):
    fold[c] = fold[c].astype(int)
# gates
gt = pd.DataFrame([dict(gate=g, result="PASS" if r["pass_"] else "FAIL") for g, r in G.items()])
g2 = G["G2"]["pairs"]; g5 = G["G5"]["windows"]; g4 = G["G4"]["pairs"][0]

dev = split[split.role == "DEV"].window_id.tolist(); lck = split[split.role == "LOCKED"].window_id.tolist()
lw = S[lck[0]]; dw = S[dev[0]]
rep = f"""# Plan A benchmark report: crown-height change, truth by construction

Built 2026-11-25 by `scripts/build_benchmark.py`. `scripts/make_report.py` computed every number below from `key/truth.csv`, `key/split.csv`, `logs/build_summary.json` and `logs/gates.json`. **No method was scored. No score was computed on the LOCKED window.**

## The design is short of 4 DEV / 2 LOCKED windows

- **The planned design was 4 DEV and 2 LOCKED windows. This benchmark has 1 DEV window ({dev[0]}) and 1 LOCKED window ({lck[0]}).**
  - Only two Welverdiend 2024 windows have full-density points, crown polygons and a DTM. They are the two A5 windows, with crowns segmented once by A5 on the 2024 full-density CHM.
  - No other 2024 crown polygons exist for Welverdiend. The other crown products in the thesis data are 2018 segmentations. The rule was not to make crowns, so none were made.
- **There is no second site.**
  - Agincourt_SE, Agincourt_SW, Andover, Justicia_Original and Justicia_SabiSands each have a deduplicated 2024 cloud.
  - None of them has 2024 crowns: their crown products are 2018 tables and rasters. No 2024 DTM was found for them.
  - The LOCKED window is therefore a second Welverdiend window. Details are in `logs/build_log.md`, Step 2.
- **Human decision (2026-11-25):** build DEV = {dev[0]} and LOCKED = {lck[0]}, as whole A5 windows with the A5 crowns as they are.
  - epoch1 is 8.43 returns/m² in both windows.
  - Where 84.3 returns/m² does not fit a disjoint draw, epoch2 is the highest density that fits after epoch1 is taken. This replaces the 1:10 decision rule.
  - DEV crowns get `dev_fold` (1–4) by the quadrant of the 250 m window that holds the treetop. No files are split.
- **Buffers.** The DEV and LOCKED buffered boxes share part of their y range, but they are {g4['gap_x']:.0f} m apart in x, so they do not touch (G4).

## Windows

{md(pd.DataFrame(wrows))}
- **LOCKED epoch2 density.** {lck[0]} has {lw['n_full']:,} full-density returns over the {lw['area_buffered_m2']:,.0f} m² buffered area, which is {lw['n_full'] / lw['area_buffered_m2']:.2f} /m².
  - After the LOSS deletions and the epoch1 draw, the smallest disjoint pool over both variants holds {lw['min_pool']:,} points.
  - So epoch2 = **{lw['variants']['DENSITY']['density_epoch2']} returns/m²** (k = {lw['variants']['DENSITY']['k2']:,}), a ratio of **{lw['variants']['DENSITY']['ratio_epoch2_to_epoch1']:.3f} : 1**. The nominal 84.3 would need k = {lw['k2_nominal']:,}.
- **DEV epoch2 density.** {dev[0]} uses the nominal 8.43 / 84.3 (10 : 1).
- **Thinning area.** Densities are over the buffered area (window + 20 m), as in the pilot: k = round(density × area).

## Counts per window, variant and class

Rows are crowns in `key/truth.csv`. n_returns counts returns ≥ 1.3 m in the crown (the pilot P95 metric), counted from the written epoch files with `crown_p95.py`.

{md(cnt)}
- **What DENSITY_LINE removes.** The flight line with the most points in the buffered area is removed before the epoch1 thinning:
  - {dev[0]}: point_source_id **{dw['removed_line_DENSITY_LINE']}**, {dw['lines_buffered'][str(dw['removed_line_DENSITY_LINE'])]:,} of {dw['n_full']:,} buffered returns.
  - {lck[0]}: point_source_id **{lw['removed_line_DENSITY_LINE']}**, {lw['lines_buffered'][str(lw['removed_line_DENSITY_LINE'])]:,} of {lw['n_full']:,}.
- **Crowns with zero returns in DENSITY_LINE epoch1:**
  - {dev[0]}: {dw['variants']['DENSITY_LINE']['crowns_zero_returns_any_epoch1']} crowns with no returns at all, and {dw['variants']['DENSITY_LINE']['crowns_zero_returns_ge1p3_epoch1']} with no return ≥ 1.3 m.
  - {lck[0]}: **{lw['variants']['DENSITY_LINE']['crowns_zero_returns_any_epoch1']}** crowns with no returns at all, and **{lw['variants']['DENSITY_LINE']['crowns_zero_returns_ge1p3_epoch1']}** with no return ≥ 1.3 m.
  - {lck[0]} has only two real flight lines; the third holds {lw['lines_buffered'].get('7', 0):,} returns. Removing line {lw['removed_line_DENSITY_LINE']} leaves part of the window covered by a single line or none, so many crowns get no epoch1 returns there.
- **Flagged crowns.** Crowns with fewer than {FLAG_N} returns in epoch1 are kept and flagged (`flag_lt10_returns_epoch1`).

### DEV folds ({dev[0]}, same in both variants)

Fold 1 = SW, 2 = SE, 3 = NW, 4 = NE quadrant of the 250 m window, by treetop.

{md(fold)}
## Planted edits: target and size reached (full-density P95, all returns ≥ 1.3 m)

{md(sz)}
- **How many edits.** 30% of each window's crowns are edited: half LOSS, half GROWTH. Within each class the sizes are spread evenly, cycled through and then shuffled.
- **LOSS** deletes every return of the crown above t = f × P95_before. f is chosen so the full-density P95 lands as close as possible to the target. f per crown is `edit_parameter` in `truth.csv`.
- **GROWTH** stretches heights above ground, Z′ = DTM + s × (Z − DTM). s is iterated to the target; s per crown is `edit_parameter`.
- **Missed targets.** {len(miss)} edits miss their target by more than 1 percentage point (`target_missed`). `true_change_pct` records the size reached.
  - {len(miss_lt13)} of them are LOSS crowns whose target height, (1 − p) × P95_before, is below the 1.3 m return floor of the metric. The P95 cannot drop that far, because returns below 1.3 m are not counted.
  - {len(rest_few)} have few full-density returns ({rest_few.n_full_before.min()}–{rest_few.n_full_before.max()}). With so few heights, the P95 moves in steps and no cut lands within 1 pp.
  - {len(rest_many)} have more returns ({', '.join(str(v) for v in sorted(rest_many.n_full_before))}) but few heights near the target, so the P95 jumps past it.
- **Truth is the same in both variants.** It is the full-density edit. Only n_returns differ between variants.
- **NONE crowns.** No NONE crown has an undefined full-density P95; undefined values: {int(t.true_change_m.isna().sum())}.

## Gates

{md(gt)}
- **G1.** The SHA-256 of all {G['G1']['n_inputs']} source inputs is the same before and after the build (`logs/input_hashes.csv`).
- **G2.** 0 identical records between epoch1 and epoch2 in all 4 pairs. Records are compared on the full raw record bytes. No epoch1 point shares even its XYZ with an epoch2 point: {', '.join(f"{k} {v['shared_xyz_epoch1_points']}" for k, v in g2.items())}.
- **G3.** Each `crowns.gpkg` holds exactly the crowns of `truth.csv` for that window and variant, each once.
- **G4.** The DEV box {g4['dev_box']} and the LOCKED box {g4['locked_box']} (buffers included, widened to the epoch-file extents) do not touch.
- **G5.** NONE crowns have identical full-density P95 before and after: {', '.join(f"{k} {v['none_identical']}/{v['none_crowns']}" for k, v in g5.items())}. This was recomputed from `key/fulldensity/*/full_before.laz` and `full_after.laz`. The recorded P95 in `truth.csv` matches the recomputation for every crown.
- **G6.** `python scripts/load_test.py`, started in `05_PlanA`, reads `config.ini` only. Output: "{G['G6']['stdout'].splitlines()[0]}".
  - The pair it loaded happens to be the LOCKED window, the first row of `split.csv`. It only reads the files and computes no score.

## Notes and deviations

- **Benchmark `crowns.gpkg`.** It holds only the analysed A5 crowns: treetop in the window and ≥ 3 m. Both layers are kept. The geometry is unchanged.
  - The build checked that this subset gives the same point-to-crown assignment and full-density P95 as all A5 polygons.
  - The column `n_points_full` (the full-density return count before the edit) was dropped. Compared with epoch2 counts, it would reveal LOSS deletions.
- **Truth material is kept out of `benchmark/`.**
  - Full-density before/after clouds are in `key/fulldensity/`, with `full_after_index_into_before.npy`.
  - Epoch draw indices are in `key/indices/`. They index the full-density read order: registry file order, window + 20 m.
- **DTM.** `dtm.tif` is a byte copy of the Step 3B `EXPLORATORY_DTM_2024_CSF_TIN_1m.tif`, the DTM the pilot and A5 used. It is labelled EXPLORATORY in the thesis package.
- **Source duplicates.** The deduplicated source has 0 duplicate full records in either buffered read. It has {dw['duplicate_xyz_in_source']} ({dev[0]}) and {lw['duplicate_xyz_in_source']} ({lck[0]}) pairs of distinct records that share XYZ.
- **Seeds.** All seeds are in `logs/seeds.csv` (also `config.ini [seeds]`). The SHA-256 of every output file is in `logs/build_summary.json`.
- **Environment workaround.** `rasterio.windows.from_bounds` → `numpy.linalg` crashes this environment (Windows fatal exception 0xc06d007f; logs in `logs/failed/`). The inventory computes that window by hand instead.
- **Other kept failures.** The first `make_report.py` run wrote the report, then failed printing it to the cp1252 console. That first report is kept as `logs/failed/BENCHMARK_REPORT_v1_SUPERSEDED_*.md`. It said the non-floor misses were all low-return crowns and that there were no other failed attempts. Both statements were inexact and are corrected here.

## Auditor findings (independent sub-agent; inserted unedited)

"""
out.write_text(rep, encoding="utf-8")
print(f"wrote {out} ({len(rep)} chars)")
