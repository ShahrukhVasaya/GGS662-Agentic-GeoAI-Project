# Selection rule

Written: 2026-11-30 14:38:32 -0500 (before the rule was applied).

Candidates are the three run winners named in each BEST.md.
A candidate is eligible if its sceptic verdict is HOLDS or HOLDS WITH
CONCERNS, and the sceptic's common-scale test moved its primary
score by no more than 0.005.
Among eligible candidates take the highest DEV fold-mean score.
If two are within 0.01 of each other, take the one with no fitted
model (fewest fitted parameters).
This rule was written after the DEV results were known and before
any LOCKED score existed.

## Amendment 1, written after the rule failed to separate two candidates and before any LOCKED score existed

Written: 2026-11-30 15:49:12 -0500

If the fitted-parameter count is equal, take the candidate with the
fewest constants in total, fixed plus fitted. If still equal, take
the higher DEV fold-mean score.
The other eligible candidate is frozen as a declared SECONDARY. It is
scored on LOCKED and reported beside the primary. It cannot replace
the primary, whatever the LOCKED result.
