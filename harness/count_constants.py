"""Block 4a, Amendment 1: mechanical count of the numeric literals on each candidate's executed code path.
Run:  run_py.bat -B harness/count_constants.py
Reads (never imports, never writes) runs/run2/methods and runs/run3/methods and harness/method.py (byte-identical
to every lab's method.py). Writes final/constant_count.json.

Executed path = the top-level definitions that fit() and predict() reach, followed by hand through the imports:
  run 2 idea_04: idea_04.py {SETTINGS, Idea04}; common.py {crown_counts, LOSS_GRID, GROWTH_GRID, tune_thresholds,
                 classify, cached, MODE_GRID, kde_mode, pooled_neighbor_ratios, pooled_mode_logratio};
                 method.py {MIN_POINT_HAG, Method}
  run 3 idea_08: idea_08.py {DGRID, STEP, EPS, W_LOC/W_CROWN, R_NB/K_NB/BW_LOC, crown_points, crown_density,
                 local_ml, local_table, Idea}; idea_04.py {Idea} (its own table mq_table, R and QS are replaced by
                 idea_08's table and never run); idea_03.py {G0, K, tune_side}; method.py {MIN_POINT_HAG, Method}
                 (idea_02.crown_values is imported by idea_04 but not called on this path)
Every int or float literal inside those definitions is listed (a negative number counts once; bools are excluded).
This is a literal count, not a judgement of which literals are design choices; that judgement is in SELECTION.md."""
import ast
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATHS = {
    "run2_idea_04": [
        ("runs/run2/methods/idea_04.py", ["SETTINGS", "Idea04"]),
        ("runs/run2/methods/common.py", ["crown_counts", "LOSS_GRID", "GROWTH_GRID", "tune_thresholds", "classify",
                                         "cached", "MODE_GRID", "kde_mode", "pooled_neighbor_ratios",
                                         "pooled_mode_logratio"]),
        ("harness/method.py", ["MIN_POINT_HAG", "Method"]),
    ],
    "run3_idea_08": [
        ("runs/run3/methods/idea_08.py", ["DGRID", "STEP", "EPS", "W_LOC", "R_NB", "crown_points", "crown_density",
                                          "local_ml", "local_table", "Idea"]),
        ("runs/run3/methods/idea_04.py", ["Idea"]),
        ("runs/run3/methods/idea_03.py", ["G0", "K", "tune_side"]),
        ("harness/method.py", ["MIN_POINT_HAG", "Method"]),
    ],
}


def top_name(node):
    if isinstance(node, (ast.FunctionDef, ast.ClassDef)):
        return [node.name]
    if isinstance(node, ast.Assign):
        out = []
        for t in node.targets:
            out += [e.id for e in (t.elts if isinstance(t, ast.Tuple) else [t]) if isinstance(e, ast.Name)]
        return out
    return []


def literals(node):
    neg = set()
    for n in ast.walk(node):
        if isinstance(n, ast.UnaryOp) and isinstance(n.op, ast.USub) and isinstance(n.operand, ast.Constant):
            neg.add(id(n.operand))
    out = []
    for n in ast.walk(node):
        if isinstance(n, ast.Constant) and type(n.value) in (int, float):
            v = -n.value if id(n) in neg else n.value
            out.append((n.lineno, v))
    return sorted(out)


def main():
    res = {}
    for cand, files in PATHS.items():
        items = []
        for rel, names in files:
            tree = ast.parse((ROOT / rel).read_text(encoding="utf-8"))
            found = set()
            for node in tree.body:
                tn = top_name(node)
                if any(n in names for n in tn):
                    found.update(n for n in tn if n in names)
                    for line, v in literals(node):
                        items.append({"file": rel, "def": "/".join(tn), "line": line, "value": v})
            missing = set(names) - found
            if missing:
                raise SystemExit(f"{rel}: not found {missing}")
        res[cand] = {"n_numeric_literals": len(items), "literals": items}
        print(cand, "numeric literals on executed path:", len(items))
    json.dump(res, open(ROOT / "final" / "constant_count.json", "w"), indent=1)


if __name__ == "__main__":
    main()
