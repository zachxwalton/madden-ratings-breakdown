# Madden Valuation System (MVS) & Ratings Breakdown

Franchise/dynasty evaluation and draft-prep pipeline built on Madden 27 player ratings, combining 5-year Age-Adjusted Player Value (AAPV) projections, the Position-Attribute Relevance Matrix (PARM), and a multi-filter CLI (draft_finder.py).

## Scope & Methodology
- Dataset: 1,989 players across 19 core skill positions (special teams K, P, and LS are excluded from core draft analysis).
- PARM: Normalizes talent scoring by weighting each position's relevant ratings and flagging anomalies.
- AAPV: Projects 5-year age-adjusted player value for draft boards, trade targets, and rebuild planning.

## Key Artifacts (analysis/output/)
- mvs_ultimate_cheat_sheet.xlsx
- mvs_evaluation_dashboard.xlsx
- mvs_fantasy_draft_suite.xlsx
- mvs_master_valuations.csv
- mvs_cheat_sheet_all_1989.csv
- mvs_aapv_rankings.csv
- fantasy_draft_board.csv
- abc_validation_summary.csv & parm_attribute_flags.csv

## CLI Usage & Tests
Run `python3 draft_finder.py --help` for CLI options, and `python3 -m unittest discover -s tests -p "test_*.py" -v` for integrity checks.
