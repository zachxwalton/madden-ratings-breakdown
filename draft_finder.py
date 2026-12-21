#!/usr/bin/env python3
"""
MVS Player Evaluation & Fantasy Draft CLI (zero external dependencies — Python stdlib).

Examples:
  # Sort by 5-Year AAPV, MVS Talent, Long-Term Dynasty Value, Win-Now, or Undervalued Gap:
  python3 draft_finder.py --sort aapv --top 20
  python3 draft_finder.py --sort longterm --max-age 24 --top 20
  python3 draft_finder.py --sort undervalued --min-ovr 70 --max-ovr 84
  python3 draft_finder.py --sort talent --pos CB --top 15

  # Compare two players head-to-head:
  python3 draft_finder.py --compare "Caleb Williams" "Josh Allen"
"""
import argparse
import csv
import os

BASE = os.path.dirname(os.path.abspath(__file__))
CSV_PATH = os.path.join(BASE, "analysis/output/mvs_master_valuations.csv")

SORT_MAP = {
    "value": ("mvs_value_score", "MVS Value"),
    "aapv": ("aapv_5yr", "5Yr AAPV"),
    "talent": ("mvs_talent", "MVS Talent"),
    "longterm": ("long_term_score", "Long-Term"),
    "winnow": ("win_now_score", "Win-Now"),
    "undervalued": ("ovr_value_gap", "MVS-OVR Gap"),
    "ovr": ("overall", "EA OVR"),
    "speed": ("speed_rating", "Speed"),
}


def find_player(rows, name_query):
    q = name_query.strip().lower()
    exact = [r for r in rows if r["full_name"].lower() == q]
    if exact:
        return exact[0]
    partial = [r for r in rows if q in r["full_name"].lower()]
    return partial[0] if partial else None


def compare_players(rows, name1, name2):
    p1 = find_player(rows, name1)
    p2 = find_player(rows, name2)
    if not p1 or not p2:
        print(f"Could not find one or both players: '{name1}', '{name2}'")
        return
    print(f"\n=== MVS HEAD-TO-HEAD COMPARISON: {p1['full_name']} vs {p2['full_name']} ===")
    fields = [
        ("Position", "position", False),
        ("Team", "team_name", False),
        ("Age", "age", False),
        ("EA OVR", "overall", True),
        ("MVS Talent (Independent)", "mvs_talent", True),
        ("MVS vs EA OVR Gap", "ovr_value_gap", True),
        ("Valuation Tag", "valuation_tag", False),
        ("5-Yr Weighted AAPV", "aapv_5yr", True),
        ("MVS Draft Value Score", "mvs_value_score", True),
        ("Win-Now Score (Yr 1)", "win_now_score", True),
        ("Long-Term Investment", "long_term_score", True),
        ("5-Yr Projection (Y1->Y5)", None, False),
        ("Trait Tier", "trait_tier", False),
        ("Speed / Accel / Strength", None, False),
    ]
    print(f"{'Metric':<28} {p1['full_name']:<26} {p2['full_name']:<26} {'Edge'}")
    print("-" * 98)
    for label, key, is_num in fields:
        if label == "5-Yr Projection (Y1->Y5)":
            v1 = f"{p1['yr1_talent']} -> {p1['yr2_talent']} -> {p1['yr3_talent']} -> {p1['yr4_talent']} -> {p1['yr5_talent']}"
            v2 = f"{p2['yr1_talent']} -> {p2['yr2_talent']} -> {p2['yr3_talent']} -> {p2['yr4_talent']} -> {p2['yr5_talent']}"
            edge = "-"
        elif label == "Speed / Accel / Strength":
            v1 = f"{p1['speed_rating']} / {p1['accel_rating']} / {p1['strength_rating']}"
            v2 = f"{p2['speed_rating']} / {p2['accel_rating']} / {p2['strength_rating']}"
            edge = "-"
        else:
            v1, v2 = p1[key], p2[key]
            if is_num:
                f1, f2 = float(v1), float(v2)
                if f1 > f2:
                    edge = f"{p1['full_name']} (+{f1 - f2:.2f})"
                elif f2 > f1:
                    edge = f"{p2['full_name']} (+{f2 - f1:.2f})"
                else:
                    edge = "Tie"
            else:
                edge = "-"
        print(f"{label:<28} {v1:<26} {v2:<26} {edge}")
    print(f"\n{p1['full_name']} Abilities: {p1['abilities_list'] or 'None'}")
    print(f"{p2['full_name']} Abilities: {p2['abilities_list'] or 'None'}")


def main():
    p = argparse.ArgumentParser(description="MVS Player Evaluation & Fantasy Draft CLI")
    p.add_argument("--sort", choices=list(SORT_MAP.keys()), default="value", help="Sort metric (value, aapv, talent, longterm, winnow, undervalued, ovr, speed)")
    p.add_argument("--asc", action="store_true", help="Sort ascending (e.g., use with --sort undervalued to find most overrated players)")
    p.add_argument("--pos", help="Position filter (e.g., QB, WR, CB, TE, HB, MIKE, REDG)")
    p.add_argument("--min-ovr", type=int, default=40, help="Minimum EA OVR")
    p.add_argument("--max-ovr", type=int, default=99, help="Maximum EA OVR")
    p.add_argument("--max-age", type=int, default=99, help="Maximum age")
    p.add_argument("--trait", choices=["all", "xfactor", "superstar", "any_ability"], default="all", help="Trait filter")
    p.add_argument("--compare", nargs=2, metavar=("PLAYER1", "PLAYER2"), help="Compare two players head-to-head")
    p.add_argument("--include-st", action="store_true", help="Include K/P/LS in unfiltered boards")
    p.add_argument("--pos-board", type=int, default=0, help="Print top N players for EVERY non-ST position")
    p.add_argument("--top", type=int, default=20, help="Number of rows to display")
    args = p.parse_args()

    with open(CSV_PATH, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))

    if args.compare:
        compare_players(rows, args.compare[0], args.compare[1])
        return

    filtered = []
    for r in rows:
        ovr = int(float(r["overall"]))
        age = int(float(r["age"]))
        if args.pos and r["position"].upper() != args.pos.upper():
            continue
        if not (args.min_ovr <= ovr <= args.max_ovr):
            continue
        if age > args.max_age:
            continue
        t = r["trait_tier"]
        if args.trait == "xfactor" and t != "X-Factor":
            continue
        if args.trait == "superstar" and not t.startswith("Superstar"):
            continue
        if args.trait == "any_ability" and t == "Star/Normal":
            continue
        if not args.pos and not args.include_st and r["position"] in ("K", "P", "LS"):
            continue
        filtered.append(r)

    sort_col, sort_label = SORT_MAP[args.sort]
    filtered.sort(key=lambda x: float(x[sort_col]), reverse=not args.asc)


    if args.pos_board > 0:
        positions = sorted({r["position"] for r in filtered if r["position"] not in ("K", "P", "LS")})
        for pos in positions:
            p_rows = [r for r in filtered if r["position"] == pos]
            p_rows.sort(key=lambda x: float(x[sort_col]), reverse=not args.asc)
            top_p = p_rows[:args.pos_board]
            print(f"\n=== {pos} (Top {len(top_p)} by {sort_label}) ===")
            for i, r in enumerate(top_p, start=1):
                print(f"  {i:2d}. {r['full_name']:<22} Age {r['age']:<2}  OVR {r['overall']:<2}  MVS {r['mvs_talent']:<5}  Gap {r['ovr_value_gap']:<6}  5YrAAPV {r['aapv_5yr']:<5}  SPD {r['speed_rating']:<2}  {r['trait_tier']}")
        return

    shown = filtered[:args.top]
    ab_w = max([len("Abilities")] + [len(r["abilities_list"]) for r in shown])
    total_w = 96 + ab_w

    print(f"Found {len(filtered)} players | Sorted by: {sort_label} ({'ASC' if args.asc else 'DESC'}) | Showing top {len(shown)}:\n")
    print(f"{'Rank':<5} {'Player':<22} {'Pos':<5} {'Age':<4} {'OVR':<4} {'MVS_Tal':<8} {'Gap':<6} {'5YrAAPV':<8} {'ValScore':<9} {'SPD':<4} {'Trait':<14} {'Abilities'}")
    print("-" * total_w)
    for idx, r in enumerate(shown, start=1):
        print(
            f"{idx:<5} {r['full_name'][:21]:<22} {r['position']:<5} {r['age']:<4} {r['overall']:<4} "
            f"{r['mvs_talent']:<8} {r['ovr_value_gap']:<6} {r['aapv_5yr']:<8} {r['mvs_value_score']:<9} "
            f"{r['speed_rating']:<4} {r['trait_tier']:<14} {r['abilities_list']}"
        )


if __name__ == "__main__":
    main()
