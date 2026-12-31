# Virat Kohli IPL batting evolution (2008–2026)

**CricketDream Research | published 31 December 2026**

Independent ball-by-ball descriptive analysis of Kohli's nineteen IPL seasons.
Canonical article: https://www.cricketdream.in/research/virat-kohli-ipl-career. This reproduction package accompanies the published original analysis.

## What is new?

The fastest career season is not automatically the greatest contextual scoring
season. In 2026, 675 runs at 165.85 SR followed the 2025 season's 657 at 144.71.
The +21.13-point change separates exactly into +18.53 points within-phase scoring
and +2.61 phase exposure. Middle-overs rate still trailed its comparable
batting cohort, with uncertainty. The 2016 vs 2026 comparison reverses in
a partial venue-matched diagnostic, so no universal superiority is claimed.

The 2026 final is a useful stress test: 75* off42, team win and Player of the
Match, but just +1.9 runs over this specific rate benchmark. The rate proxy
cannot measure wicket preservation or the value of meeting the chase target.

## Reproduce

Download the IPL JSON archive at Cricsheet independently; verify the SHA256
recorded in INPUT-CHECKSUMS.txt (the 29 December 2026 snapshot). No raw archive
is distributed here. Python 3.10+ standard library only.

    python3 analyze.py /path/to/ipl_json.zip ./replicated
    python3 validate.py /path/to/ipl_json.zip ./replicated

See README.txt for exact definitions, coverage limits, cell references, venue
and innings-order diagnostic, midpoint decomposition, and bootstrap.
275 batting innings, 512 cells, 19 official batting-season totals and all
18 eligible 2026 opening peers independently validated. No causal or forecast
claim, no player image or third-party article text.

## Data and rights

Contains information from [Cricsheet](https://cricsheet.org/downloads/) under
[ODC-BY 1.0](https://opendatacommons.org/licenses/by/1-0/).
Underlying data and derived database attribution are unaffected. Original
editorial text, code and chart composition © 2026 CricketDream Research.
Full license included. Use of this package is subject to the applicable rights
of the original data and content.
