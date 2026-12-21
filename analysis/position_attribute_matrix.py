#!/usr/bin/env python3

import csv
import os

OUTPUT = "analysis/output/position_attribute_matrix.csv"

ATTRIBUTES = [
    "accel_rating", "agility_rating", "awareness_rating",
    "bcv_rating", "block_shed_rating", "break_sack_rating",
    "break_tackle_rating", "carry_rating", "catch_rating",
    "change_of_direction_rating", "cit_rating",
    "finesse_moves_rating", "hit_power_rating",
    "impact_block_rating", "injury_rating", "juke_move_rating",
    "jump_rating", "kick_acc_rating", "kick_power_rating",
    "kick_ret_rating", "lead_block_rating", "man_cover_rating",
    "pass_block_finesse_rating", "pass_block_power_rating",
    "pass_block_rating", "play_action_rating", "play_rec_rating",
    "power_moves_rating", "press_rating", "pursuit_rating",
    "release_rating", "route_run_deep_rating",
    "route_run_med_rating", "route_run_short_rating",
    "run_block_finesse_rating", "run_block_power_rating",
    "run_block_rating", "spec_catch_rating", "speed_rating",
    "spin_move_rating", "stamina_rating", "stiff_arm_rating",
    "strength_rating", "tackle_rating", "throw_acc_deep_rating",
    "throw_acc_mid_rating", "throw_acc_short_rating",
    "throw_on_run_rating", "throw_power_rating",
    "throw_under_pressure_rating", "tough_rating",
    "truck_rating", "zone_cover_rating"
]

# Attributes are classified by football relevance,
# not by their numerical impact on overall rating.

GROUPS = {

    "QB": {
        "CORE": """
        awareness_rating break_sack_rating play_action_rating
        throw_acc_deep_rating throw_acc_mid_rating
        throw_acc_short_rating throw_on_run_rating
        throw_power_rating throw_under_pressure_rating
        """,
        "SECONDARY": """
        accel_rating agility_rating speed_rating
        carry_rating injury_rating stamina_rating
        tough_rating
        """
    },

    "HB": {
        "CORE": """
        accel_rating agility_rating bcv_rating break_tackle_rating
        carry_rating change_of_direction_rating speed_rating
        juke_move_rating spin_move_rating stiff_arm_rating
        truck_rating awareness_rating
        """,
        "SECONDARY": """
        catch_rating strength_rating jump_rating
        kick_ret_rating stamina_rating injury_rating
        tough_rating
        """
    },

    "FB": {
        "CORE": """
        awareness_rating carry_rating lead_block_rating
        impact_block_rating run_block_rating strength_rating
        break_tackle_rating bcv_rating
        """,
        "SECONDARY": """
        accel_rating speed_rating catch_rating
        pass_block_rating run_block_power_rating
        run_block_finesse_rating truck_rating
        injury_rating stamina_rating
        """
    },

    "WR": {
        "CORE": """
        speed_rating accel_rating agility_rating
        catch_rating cit_rating spec_catch_rating
        release_rating route_run_short_rating
        route_run_med_rating route_run_deep_rating
        jump_rating change_of_direction_rating
        """,
        "SECONDARY": """
        awareness_rating carry_rating kick_ret_rating
        injury_rating stamina_rating tough_rating
        """
    },

    "TE": {
        "CORE": """
        catch_rating cit_rating spec_catch_rating
        route_run_short_rating route_run_med_rating
        route_run_deep_rating release_rating
        run_block_rating pass_block_rating
        strength_rating impact_block_rating
        awareness_rating
        """,
        "SECONDARY": """
        speed_rating accel_rating jump_rating
        lead_block_rating pass_block_power_rating
        run_block_power_rating break_tackle_rating
        injury_rating stamina_rating
        """
    },

    "OL": {
        "CORE": """
        awareness_rating strength_rating
        pass_block_rating pass_block_power_rating
        pass_block_finesse_rating run_block_rating
        run_block_power_rating run_block_finesse_rating
        impact_block_rating
        """,
        "SECONDARY": """
        agility_rating accel_rating speed_rating
        lead_block_rating injury_rating
        stamina_rating tough_rating
        """
    },

    "EDGE": {
        "CORE": """
        accel_rating speed_rating strength_rating
        block_shed_rating finesse_moves_rating
        power_moves_rating tackle_rating pursuit_rating
        hit_power_rating awareness_rating play_rec_rating
        """,
        "SECONDARY": """
        agility_rating change_of_direction_rating
        impact_block_rating jump_rating
        stamina_rating injury_rating tough_rating
        """
    },

    "DT": {
        "CORE": """
        strength_rating block_shed_rating
        finesse_moves_rating power_moves_rating
        tackle_rating hit_power_rating
        awareness_rating play_rec_rating
        """,
        "SECONDARY": """
        accel_rating agility_rating speed_rating
        pursuit_rating impact_block_rating
        stamina_rating injury_rating tough_rating
        """
    },

    "LB": {
        "CORE": """
        awareness_rating play_rec_rating tackle_rating
        pursuit_rating block_shed_rating hit_power_rating
        speed_rating accel_rating strength_rating
        """,
        "SECONDARY": """
        agility_rating man_cover_rating zone_cover_rating
        press_rating jump_rating
        finesse_moves_rating power_moves_rating
        change_of_direction_rating stamina_rating
        injury_rating tough_rating
        """
    },

    "CB": {
        "CORE": """
        speed_rating accel_rating agility_rating
        man_cover_rating zone_cover_rating press_rating
        play_rec_rating awareness_rating
        change_of_direction_rating jump_rating
        """,
        "SECONDARY": """
        catch_rating tackle_rating pursuit_rating
        hit_power_rating kick_ret_rating
        injury_rating stamina_rating
        """
    },

    "S": {
        "CORE": """
        speed_rating accel_rating awareness_rating
        play_rec_rating zone_cover_rating
        man_cover_rating tackle_rating pursuit_rating
        hit_power_rating
        """,
        "SECONDARY": """
        agility_rating change_of_direction_rating
        press_rating jump_rating catch_rating
        block_shed_rating strength_rating
        injury_rating stamina_rating tough_rating
        """
    },

    "K": {
        "CORE": """
        kick_acc_rating kick_power_rating
        awareness_rating
        """,
        "SECONDARY": """
        strength_rating injury_rating tough_rating
        """
    },

    "P": {
        "CORE": """
        kick_power_rating kick_acc_rating
        awareness_rating
        """,
        "SECONDARY": """
        strength_rating injury_rating tough_rating
        """
    },

    "LS": {
        "CORE": """
        awareness_rating strength_rating
        pass_block_rating pass_block_power_rating
        pass_block_finesse_rating
        run_block_rating run_block_power_rating
        run_block_finesse_rating impact_block_rating
        """,
        "SECONDARY": """
        agility_rating stamina_rating injury_rating
        lead_block_rating tough_rating
        """
    }
}

POSITION_GROUPS = {
    "QB": "QB",
    "HB": "HB",
    "FB": "FB",
    "WR": "WR",
    "TE": "TE",
    "LT": "OL",
    "LG": "OL",
    "C": "OL",
    "RG": "OL",
    "RT": "OL",
    "LEDG": "EDGE",
    "REDG": "EDGE",
    "DT": "DT",
    "MIKE": "LB",
    "WILL": "LB",
    "SAM": "LB",
    "CB": "CB",
    "FS": "S",
    "SS": "S",
    "K": "K",
    "P": "P",
    "LS": "LS"
}


def build_matrix():
    rows = []

    for position, group in POSITION_GROUPS.items():
        core = set(GROUPS[group]["CORE"].split())
        secondary = set(GROUPS[group]["SECONDARY"].split())

        if core & secondary:
            raise ValueError(f"Overlapping classifications: {position}")

        for attr in ATTRIBUTES:
            if attr in core:
                classification = "CORE"
            elif attr in secondary:
                classification = "SECONDARY"
            else:
                classification = "EXCLUDED"

            rows.append({
                "position": position,
                "attribute": attr,
                "classification": classification
            })

    return rows


def main():
    rows = build_matrix()

    os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)

    with open(OUTPUT, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["position", "attribute", "classification"]
        )
        writer.writeheader()
        writer.writerows(rows)

    print("\nMVS POSITION-ATTRIBUTE MATRIX")
    print("=" * 40)
    print(f"Positions: {len(POSITION_GROUPS)}")
    print(f"Attributes: {len(ATTRIBUTES)}")
    print(f"Total classifications: {len(rows)}")

    for position in POSITION_GROUPS:
        position_rows = [
            r for r in rows if r["position"] == position
        ]
        counts = {
            category: sum(
                r["classification"] == category
                for r in position_rows
            )
            for category in ("CORE", "SECONDARY", "EXCLUDED")
        }

        print(
            f"{position:5} | "
            f"Core: {counts['CORE']:2} | "
            f"Secondary: {counts['SECONDARY']:2} | "
            f"Excluded: {counts['EXCLUDED']:2}"
        )

    print("=" * 40)
    print(f"Created: {OUTPUT}")


if __name__ == "__main__":
    main()
