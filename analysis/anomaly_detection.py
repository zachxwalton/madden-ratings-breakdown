#!/usr/bin/env python3

import csv
import os
import statistics
from collections import defaultdict

INPUT = "scraper/output/madden27_ratings.csv"
MATRIX = "analysis/output/position_attribute_matrix.csv"
OUTPUT = "analysis/output/parm_anomalies.csv"

MIN_SAMPLE_SIZE = 10
Z_THRESHOLD = 3.0


def main():
    classifications = {}

    with open(MATRIX, newline="") as f:
        for row in csv.DictReader(f):
            if row["classification"] in ("CORE", "SECONDARY"):
                classifications[
                    (row["position"], row["attribute"])
                ] = row["classification"]

    with open(INPUT, newline="") as f:
        players = list(csv.DictReader(f))

    groups = defaultdict(list)

    for player in players:
        position = player["position"]

        for (pos, attr), classification in classifications.items():
            if pos != position:
                continue

            try:
                value = float(player[attr])
            except (ValueError, TypeError, KeyError):
                continue

            if not 0 <= value <= 100:
                continue

            groups[(position, attr)].append((player, value, classification))

    anomalies = []

    for (position, attr), records in sorted(groups.items()):
        values = [record[1] for record in records]

        if len(values) < MIN_SAMPLE_SIZE:
            continue

        mean = statistics.mean(values)
        stdev = statistics.stdev(values)

        if stdev == 0:
            continue

        for player, value, classification in records:
            z_score = (value - mean) / stdev

            if abs(z_score) < Z_THRESHOLD:
                continue

            anomalies.append({
                "player_id": player["player_id"],
                "player": player["full_name"],
                "team": player["team_name"],
                "position": position,
                "attribute": attr,
                "classification": classification,
                "value": value,
                "position_mean": round(mean, 2),
                "position_std_dev": round(stdev, 2),
                "z_score": round(z_score, 2),
                "direction": "HIGH" if z_score > 0 else "LOW"
            })

    fields = [
        "player_id", "player", "team", "position",
        "attribute", "classification", "value",
        "position_mean", "position_std_dev",
        "z_score", "direction"
    ]

    anomalies.sort(
        key=lambda x: abs(x["z_score"]),
        reverse=True
    )

    os.makedirs("analysis/output", exist_ok=True)

    with open(OUTPUT, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(anomalies)

    print("=" * 45)
    print("MVS PARM ANOMALY DETECTION")
    print("=" * 45)
    print(f"Players analyzed: {len(players)}")
    print(f"Relevant attributes: {len(classifications)}")
    print(f"Position groups: {len(groups)}")
    print(f"Anomalies detected: {len(anomalies)}")
    print(f"Output: {OUTPUT}")
    print("=" * 45)


if __name__ == "__main__":
    main()
