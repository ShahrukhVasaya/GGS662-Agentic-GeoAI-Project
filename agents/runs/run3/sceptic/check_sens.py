"""Extra: sensitivity of the idea_08 score to its untuned design constants (set at runtime, file unchanged)."""
import json
from common import *

truth = load_truth()
pair = load_pair("DENSITY")
base = dict(R_NB=idea_08.R_NB, BW_LOC=idea_08.BW_LOC, W_LOC=idea_08.W_LOC, W_CROWN=idea_08.W_CROWN)
settings = [{}, {"R_NB": 0.5}, {"R_NB": 1.0}, {"BW_LOC": 0.04}, {"BW_LOC": 0.09},
            {"W_LOC": 0.5, "W_CROWN": 0.48}, {"W_LOC": 0.9, "W_CROWN": 0.08}]
out = []
for s in settings:
    for k, v in base.items():
        setattr(idea_08, k, s.get(k, v))
    clear_caches()
    cv = S.cross_validate(idea_08.Idea, pair, truth)
    out.append({"setting": s or "default", "mean": cv["mean"], "folds": cv["fold_scores"]})
    print(out[-1], flush=True)
json.dump(out, open(os.path.join(OUT, "sens.json"), "w"), indent=1, default=str)
