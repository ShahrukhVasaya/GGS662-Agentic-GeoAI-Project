# FACTS addendum (Block 7b)

Block 7 slips and failed runs that FACTS.md does not list. FACTS.md was written on 2026-12-03 at 20:48:36 -0500,
before these events, and it is not changed. Single facts with their source; numbering continues from FACTS.md (1-107).
Group: limits and rule breaks.

108. Block 7, 2026-12-03 20:49:53-20:49:55: the first runs of fig_r1_r5.py and fig_l2_v2.py failed before starting (a shell loop escaped the script name); logs kept (fig_r1_r5_run.log, fig_l2_v2_run.log). Source: `logs/block7/log.md` lines 30-31
109. Block 7: the Part A addendum (R1_fig_ideas_redrawn_r5.png, L2_dev_vs_locked_v2.png; 20:49:35-20:50:14) ran after Gate 2 had declared Parts A to C complete and after the input hashes were taken. Source: `logs/block7/log.md` lines 29-31; `logs/block7/AUDIT.md` line 135
110. Block 7: results/ideas_all_runs.csv, an input of the Part A addendum, was missing from logs/block7/input_hashes_parts_ABC.txt (appended in Block 7b). Source: `logs/block7/AUDIT.md` line 135
111. Block 7, 2026-12-03 20:51:25: stage_repo.py run 1 stopped before creating anything (its data-path check matched "benchmark" inside the file name build_benchmark.py). Source: `logs/block7/log.md` lines 35-36
112. Block 7, 2026-12-03 20:51:35: stage_repo_r2.py crashed on a bad regex escape after creating 07_Repo and copying one file (scripts/harness/b2fplus.py, byte-identical to its origin). Source: `logs/block7/log.md` lines 36-40
113. Block 7: 07_Repo existed (born 2026-12-03 20:51:35) before the human approved continuing in it (2026-12-04 13:44:39), against the rule that 07_Repo must not exist before staging. Source: `logs/block7/AUDIT.md` line 120
114. Block 7: M1_method_box_diagram_v2.png cites logs/block7/M1_label_sources.csv in its title instead of M1_label_sources_v2.csv (the two files are byte-identical). Source: `logs/block7/AUDIT.md` line 77
115. Block 7: 07_Repo/STAGING_REPORT.md names logs/block7/stage_repo.py as the generator of the 4 generated files; stage_repo_r3.py made them. Source: `logs/block7/AUDIT.md` line 122
116. Block 7: the log line "2026-12-04 13:45:26 Human chose" carries the append time; the human answered at 13:44:39. Source: `logs/block7/AUDIT.md` line 137
117. Block 7: the log time 20:51:25 for stage_repo.py is the run time; the script was written at 20:51:22. Source: `logs/block7/AUDIT.md` line 138
