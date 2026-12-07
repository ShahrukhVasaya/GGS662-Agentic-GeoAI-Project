"""Block 6: main text of results/POSTHOC_BASELINE_REPORT.md (written to logs/block6/POSTHOC_main.md; the final report
is this text plus the auditor's findings, assembled later). Numbers are read from:
results/posthoc_baselines_table.csv (B2+, B2F+, B5+), results/dev_final_table.csv (PRIMARY, SECONDARY, DEV cv),
results/robustness_v4T_table.csv (PRIMARY, SECONDARY, v4T Test 1 = "transfer"), logs/block6/timing.json,
logs/block6/posthoc_summary.json, final/POSTHOC_BASELINE_PLAN.md (time).
Run: harness\\run_py.bat -B logs\\block6\\posthoc_report.py"""
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
RES = ROOT / "results"; LOG = ROOT / "logs" / "block6"
P, S = "method_frozen (PRIMARY)", "method_secondary_frozen (SECONDARY)"
ORDER = [("B2+", "B2+"), ("B2F+", "B2F+ (post hoc)"), ("B5+", "B5+ (post hoc)"), (P, "PRIMARY"), (S, "SECONDARY")]


def row(t, m, v, extra):
    s = t[(t.method == m) & (t.variant == v)]
    for k, val in extra.items():
        s = s[s[k] == val]
    a = s[s.subset == "all"]; c = s[s.subset == "covered"]
    g = lambda d, **kw: float(d[(d[list(kw)] == pd.Series(kw)).all(axis=1)]["value"].iloc[0])
    mean = g(a, metric="primary_cv_mean")
    folds = [g(a, metric="primary_fold", group=f"fold{k}") for k in (1, 2, 3, 4)]
    cov = g(c, metric="primary_cv_mean")
    rec = [g(a, metric="recall", group="all", **{"class": x}) for x in ("NONE", "LOSS", "GROWTH")]
    ncc = g(a, metric="none_called_changed", group="all")
    return mean, folds, cov, rec, ncc


def table(v, test):
    ph = pd.read_csv(RES / "posthoc_baselines_table.csv")
    lines = ["| method | primary | folds 1 / 2 / 3 / 4 | covered crowns | recall NONE | recall LOSS | recall GROWTH | NONE called changed |",
             "|---|---|---|---|---|---|---|---|"]
    if test == "cv":
        ref = pd.read_csv(RES / "dev_final_table.csv"); rx = {}
    else:
        ref = pd.read_csv(RES / "robustness_v4T_table.csv"); rx = {"test": "transfer"}
    for m, lab in ORDER:
        if m in ("B2+", "B2F+", "B5+"):
            mean, folds, cov, rec, ncc = row(ph, m, v, {"test": test})
        else:
            mean, folds, cov, rec, ncc = row(ref, m, v, rx)
        lines.append(f"| {lab} | {mean:.4f} | {' / '.join(f'{x:.4f}' for x in folds)} | {cov:.4f} | {rec[0]:.3f} | "
                     f"{rec[1]:.3f} | {rec[2]:.3f} | {100 * ncc:.1f} % |")
    return "\n".join(lines)


def main():
    out = LOG / "POSTHOC_main.md"
    if out.exists():
        raise SystemExit("exists")
    tim = json.load(open(LOG / "timing.json")); ps = json.load(open(LOG / "posthoc_summary.json"))
    plan_t = [l for l in (ROOT / "final" / "POSTHOC_BASELINE_PLAN.md").read_text(encoding="utf-8").splitlines()
              if l.startswith("Written:")][0]
    tt = "\n".join(f"| {r['key']} | {r['fit_s']:.2f} | {r['predict_s']:.4f} | {r['total_s']:.2f} | {r['started']} |" for r in tim["runs"])
    rep = ps["b2plus_reproduction"]
    doc = f"""# Post hoc baselines B2F+ and B5+ (exploratory) — Block 6

**These baselines were added on 3 Dec 2026, after the LOCKED result was known. They are scored on DEV only and are
exploratory.** Plan: final/POSTHOC_BASELINE_PLAN.md ({plan_t.replace('Written: ', 'written ')}), before any of them was coded or
scored. They change nothing: not the frozen methods, not the selection, not any LOCKED result.

## Definitions (harness/b2fplus.py, harness/b5plus.py)

- **B2F+**: B2+ with crown height from first returns only (return_number = 1), no thinning: P95 of first returns
  >= 1.3 m per epoch; percent change; B2 grid search unchanged; vanished-crown rule of B2+ unchanged.
- **B5+**: first returns only. epoch2 first returns thinned at random, window-wide, to the epoch1 first-return count of
  the pair (same buffered window, so equal density); 10 replicates, seeds 663001-663010; per replicate the crown P95
  of kept first returns >= 1.3 m; epoch2 height = median over replicates holding at least one such return; epoch1
  height = P95 of epoch1 first returns >= 1.3 m; then the B2 grid search and the B2+ vanished-crown rule.
- **Vanished-crown rule, both**: unchanged from B2+ (b2plus.vanished: >= 1 epoch1 return >= 1.3 m and none in epoch2,
  all returns, unthinned). For B5+ the brief says "the same vanished-crown rule as B2+"; for B2F+ "as B2+" was read the
  same way. A first-returns-only rule would be a different baseline and was not scored.

Scoring: harness/posthoc_score.py, same scorer. DEV = 4-fold CV by dev_fold on DEV v4. v4T Test 1 = for each fold, fit
on the other three folds of v4, predict v4T (harness/robustness_v4T.transfer). PRIMARY and SECONDARY are not re-scored:
their rows are copied from results/dev_final_table.csv and results/robustness_v4T_table.csv.

**Reproduction check (decision rule): passed.** B2+ re-scored here equals the Block 4a table row for row
(cv: {rep['cv']['rows_new']} of {rep['cv']['rows_ref']} rows identical) and the Block 4b v4T table
(transfer: {rep['transfer']['rows_new']} of {rep['transfer']['rows_ref']} identical); DEV DENSITY {ps['b2plus_dev_density_cv_mean']!r}.

## 1. DEV, 4-fold CV

### DENSITY

{table('DENSITY', 'cv')}

### DENSITY_LINE

{table('DENSITY_LINE', 'cv')}

## 2. v4T Test 1 (fit on v4, predict v4T: LOSS made by removing the top of the crown)

### DENSITY

{table('DENSITY', 'transfer')}

### DENSITY_LINE

{table('DENSITY_LINE', 'transfer')}

Full tables: results/posthoc_baselines_table.csv (long format; columns method, variant, test, subset, metric, group,
class, hits, n, value; includes the breakdowns and confusion matrices); per-crown predictions:
results/posthoc_predictions.csv.

## 3. Cost and speed (DEV DENSITY, one run each, this PC: {tim['machine']}, Python {tim['python']})

Fit on all 1951 DEV DENSITY crowns, then predict the same pair; data loading not timed; harness/time_methods.py,
logs/block6/timing.json.

| method | fit (s) | predict (s) | total (s) | started |
|---|---|---|---|---|
{tt}

B5+, PRIMARY and SECONDARY compute their per-crown change during fit and cache it by pair, so their predict time is a
lookup; B2+ recomputes the P95 change in predict. One run each: no spread is measured.

## Auditor findings (added unedited: byte copy of logs/block6/auditor/AUDIT.md)

"""
    with open(out, "x", encoding="utf-8") as f:
        f.write(doc)
    print(doc)


if __name__ == "__main__":
    main()
