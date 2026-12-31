CricketDream Research: Virat Kohli IPL batting evolution, 2008–2026.
Draft prepared 31 December 2026. Archive snapshot acquired 29 December 2026.

Reproduce with Python 3.10+ (standard library only):
  python3 analyze.py /path/to/ipl_json.zip ./output
  python3 validate.py /path/to/ipl_json.zip ./output
Raw archive available independently from Cricsheet (not redistributed).
Input SHA256 recorded in INPUT-CHECKSUMS.txt. Results hashes in CHECKSUMS.txt.
Contains information from Cricsheet (https://cricsheet.org/downloads/) under
ODC-BY 1.0 (https://opendatacommons.org/licenses/by/1-0/). License text included.
Derived database/CSV files retain data attribution. Original editorial text,
chart composition and analysis copyright © 2026 CricketDream Research.
The underlying third-party data and its license are unaffected.

COVERAGE
1243 match files from 2008-04-18 through 2026-05-31. Stable person identifier
ba607b88. 282 roster appearances (official 283; difference in 2012), 275 batting
innings, 9336 runs, 6926 credited balls, 231 dismissals, 44 not-outs, 844 fours,
316 sixes, 9 centuries and 68 fifties. Every season's batting totals,
dismissals/not-outs and boundary counts reconcile with the published IPL player
profile. No assumption about why the appearance is absent; no missing batting
counts reconstructed. Official 2026 final 75* from 42, team win and POTM.
The study covers IPL, not T20I/ODI/international cricket.

BALL ACCOUNTING
Batter runs only. Exclude super overs and wides from credited ball count;
include non-wide no-balls, matching the scorecard convention (19 target
career no-balls). Dismissals include non-striker run-outs; retired hurt and
retired not out excluded. Boundaries exclude non-boundary four/six. Zero
batter runs not necessarily a team dot ball. Position from first appearance
of each batter or non-striker; groups positions 1–2, 3–5, 6+. Phases are over
groups 1–6, 7–15, 16–20 (not actual powerplay field restrictions in shortened
innings). First-ten-ball sample is the actual number of credited balls faced
up to ten, so short dismissals contribute fewer balls. Roster appearances and
batting innings are different. Team name retained as archived.

STANDARD RATE
For every delivery cell, aggregate other batters' runs divided by other
batters' credited balls in same IPL season, over phase and role group,
excluding Kohli from all denominators. Expected runs = target balls x
other-batter cell runs per ball. Sum expected runs across his actual observed
balls; actual minus expected is surplus; 100*surplus/balls is contextual gap
in strike-rate points. Not an AI predictor, replacement-level player rating,
win probability or causal effect. Retrospective observed role is not
randomized. Additional diagnostic matches season+phase only (ignores role);
another matches season+phase+role+innings order; venue variant matches exact
venue string and requires >=100 other credited balls in a cell. Venue sample
is explicitly partial: both baseline and venue-adjusted results are computed
on the same covered balls to distinguish different sample from adjustment.
All reference cells exclude target.

UNCERTAINTY
5,000 whole-innings cluster bootstrap resamples with replacement, per season,
role or phase; seed 20261231. For each draw compute pooled gap, fixed observed
other-batter references. Report empirical 2.5 and 97.5 percentile indices
(floor order statistic), rounded UI only. Conditional observed variability,
not confidence in a future season, ignores peer-estimation uncertainty,
selection, dependence across seasons, opposition, venue beyond chosen
variant, pitch, wicket state, target, injuries and other unobserved factors.
Multiple comparisons exploratory/uncorrected, especially small death-overs
samples. A point comparison may reverse under plausible benchmarks.

2025 TO 2026 MIDPOINT DECOMPOSITION
Each phase's rate q_y and share w_y of actual balls. Difference in weighted
overall rate equals sum over phases of (w_2025+w_2026)/2*(q_2026-q_2025)
plus (q_2025+q_2026)/2*(w_2026-w_2025). Multiply 100 for strike-rate points.
This exact arithmetic decomposition is not causal and is of raw rates, not
the context-adjusted gap. Slider closes a chosen fraction of the observed
2026 middle-overs scoring gap holding every actual ball fixed; no prediction
or simulated dismissals. No claim about additional team runs or wins.

PEERS AND OUTCOMES
2026 opening peer group includes all players with >=150 balls at positions
1–2, based on actual opening-ball totals. Independent validator checks
registry ID aggregates. Current cohort is not a ranking of batting ability.
Results from archive winner field; no-decision rows retained for total but
excluded from decided-win/loss summaries. Player of the Match from archive
award field for batting-innings sample. "High-surplus win" is a team win AND
actual batter runs minus expected at least +10/+15/+20. Chosen descriptive
threshold, not official award, causal win contribution or win probability.
Wicket preservation, target, teammates and relative match situation can
matter much more: 2026 final 75* from 42 earned POTM with only +1.9 runs
scoring surplus under main baseline. Runs in wins/losses reflect opportunity
and game state.

INDEPENDENT VALIDATION
validate.py reconstructs batting order with registry IDs, accumulates per
innings and independently rebuilds reference cells, season totals, 18 eligible
opening peers, result, award and threshold counts. It independently checks
venue-covered rates, all season/phase bootstrap intervals and the exact midpoint identity. All 275 innings, 512 benchmark cells, 19 official
season batting totals and 2026 final validated. Source confirmation ledger
maintained separately. No protected article text or raw archive redistributed.
