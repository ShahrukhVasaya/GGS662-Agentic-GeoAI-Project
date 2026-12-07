# Freeze

Frozen: 2026-11-30 15:52:15 -0500, by harness/freeze.py (byte copy, shutil.copyfile).

Selection: SELECTION_RULE.md with Amendment 1; applied in SELECTION.md.

- **PRIMARY:** run 2 idea_04, KDE mode of pooled neighbour log ratios -> `final/method_frozen.py`.
- **SECONDARY:** run 3 idea_08, spatially local maximum-likelihood scaling -> `final/method_secondary_frozen.py`.
  Scored on LOCKED and reported beside the primary; it cannot replace the primary, whatever the LOCKED result.

Neither file may be changed or tuned after this point.

## Files and SHA-256

Each copy's SHA-256 equals its archived source under runs/ and the 06_Lab_runN file it was archived from.
method.py and baselines.py are not archived under runs/; they come from the lab and are also byte-identical
to harness/method.py and harness/baselines.py.

| role | frozen file (under final/) | archived source (under 05_PlanA) | lab source | SHA-256 |
|---|---|---|---|---|
| PRIMARY | method_frozen.py | runs/run2/methods/idea_04.py | 06_Lab_run2/methods/idea_04.py | b42a23339e5b1e153a3cf9f03b560861d86304ceab0e109f9f2f533ec2aaa6ff |
| PRIMARY | primary_imports/common.py | runs/run2/methods/common.py | 06_Lab_run2/methods/common.py | 0f92d05b5a423614a473d95163d1b489321f1f320eb7fd0a484e2651ce644dbe |
| PRIMARY | primary_imports/method.py | (not archived under runs/) | 06_Lab_run2/method.py | e39cc6fdcfe9e82da10287e3c0cec0e24882ccfec4df15a9293ff59d1b8bbaf7 |
| SECONDARY | method_secondary_frozen.py | runs/run3/methods/idea_08.py | 06_Lab_run3/methods/idea_08.py | 9eea8323221033901c19e1fc677f7d7dae360cce9774ea3a0ada26c9ee49b944 |
| SECONDARY | secondary_imports/idea_04.py | runs/run3/methods/idea_04.py | 06_Lab_run3/methods/idea_04.py | 98516ccb5008d520d7fb8e3ffb07d34e4588f860f96075170ab52f0ee56c3776 |
| SECONDARY | secondary_imports/idea_03.py | runs/run3/methods/idea_03.py | 06_Lab_run3/methods/idea_03.py | cade105e5a86f1632cac4791efc61d77e54c36cd3fe7e1c819d3491e9928fb5c |
| SECONDARY | secondary_imports/idea_02.py | runs/run3/methods/idea_02.py | 06_Lab_run3/methods/idea_02.py | 6a53bb8d1f39af3bef015b906b5242b0cbe97c547384b2dfffb6bb72b6035aeb |
| SECONDARY | secondary_imports/method.py | (not archived under runs/) | 06_Lab_run3/method.py | e39cc6fdcfe9e82da10287e3c0cec0e24882ccfec4df15a9293ff59d1b8bbaf7 |
| SECONDARY | secondary_imports/baselines.py | (not archived under runs/) | 06_Lab_run3/baselines.py | 31149031fe2e6bf186d2bdf20ae2ebf4bb3632349e9cea035aa6b27a156b72ef |

## How the frozen files are imported

- PRIMARY: put `final/primary_imports` first on sys.path, then load `final/method_frozen.py`; class `Idea04`.
- SECONDARY: put `final/secondary_imports` first on sys.path, then load `final/method_secondary_frozen.py`; class `Idea`. Its own sys.path line adds `05_PlanA` (it holds no Python module); idea_04.py adds `final/` (no module named method, baselines or idea_0N there).
- Run each in its own Python process: both cache per-pair tables by id(pair), and both define a module named idea_04 or common.
