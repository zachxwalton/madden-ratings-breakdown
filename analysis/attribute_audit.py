#!/usr/bin/env python3

import csv
import os
import statistics
from collections import Counter, defaultdict
from datetime import datetime

INPUT = "scraper/output/madden27_ratings.csv"
OUTPUT_DIR = "analysis/output"

os.makedirs(OUTPUT_DIR, exist_ok=True)

def write_csv(filename, rows, fields):
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)
    print(f"Created: {path} ({len(rows)} records)")

def main():
    with open(INPUT, newline="") as f:
        players = list(csv.DictReader(f))

    if not players:
        raise ValueError("Database is empty.")

    attributes = [
        key for key in players[0]
        if key.endswith("_rating")
    ]

    issues = []
    position_stats = []
    outliers = []
    variation = []

    ids = Counter(p["player_id"] for p in players)

    # 1. Player identity audit
    for player in players:
        if ids[player["player_id"]] > 1:
            issues.append({
                "player_id": player["player_id"],
                "player": player["full_name"],
                "position": player["position"],
                "issue": "Duplicate player ID",
                "attribute": "",
                "value": player["player_id"]
            })

    # 2. Attribute validation
    for player in players:
        for attr in attributes:
            raw = player.get(attr, "")

            try:
                value = int(raw)
            except (ValueError, TypeError):
                issues.append({
                    "player_id": player["player_id"],
                    "player": player["full_name"],
                    "position": player["position"],
                    "issue": "Missing or nonnumeric attribute",
                    "attribute": attr,
                    "value": raw
                })
                continue

            if not 0 <= value <= 100:
                issues.append({
                    "player_id": player["player_id"],
                    "player": player["full_name"],
                    "position": player["position"],
                    "issue": "Rating outside 0-100",
                    "attribute": attr,
                    "value": value
                })

    # 3. Position-specific statistics
    groups = defaultdict(list)

    for player in players:
        groups[player["position"]].append(player)

    for position, group in sorted(groups.items()):
        for attr in attributes:
            values = [int(p[attr]) for p in group if p[attr].isdigit()]

            if not values:
                continue

            mean = statistics.mean(values)
            median = statistics.median(values)
            minimum = min(values)
            maximum = max(values)
            stdev = statistics.stdev(values) if len(values) > 1 else 0

            position_stats.append({
                "position": position,
                "attribute": attr,
                "player_count": len(values),
                "mean": round(mean, 2),
                "median": round(median, 2),
                "minimum": minimum,
                "maximum": maximum,
                "std_dev": round(stdev, 2)
            })

            variation.append({
                "position": position,
                "attribute": attr,
                "player_count": len(values),
                "std_dev": round(stdev, 2),
                "unique_values": len(set(values)),
                "min": minimum,
                "max": maximum
            })

            # 4. Position-specific outlier detection
            # Only use statistical flags when sample size is sufficient.
            if len(values) < 10 or stdev == 0:
                continue

            for player in group:
                value = int(player[attr])
                z_score = (value - mean) / stdev

                if abs(z_score) >= 3:
                    outliers.append({
                        "player_id": player["player_id"],
                        "player": player["full_name"],
                        "team": player["team_name"],
                        "position": position,
                        "attribute": attr,
                        "value": value,
                        "position_mean": round(mean, 2),
                        "position_std_dev": round(stdev, 2),
                        "z_score": round(z_score, 2),
                        "direction": "High" if z_score > 0 else "Low"
                    })

    # 5. Export reports
    write_csv(
        "attribute_data_issues.csv",
        issues,
        ["player_id", "player", "position", "issue", "attribute", "value"]
    )

    write_csv(
        "position_attribute_stats.csv",
        position_stats,
        ["position", "attribute", "player_count", "mean",
         "median", "minimum", "maximum", "std_dev"]
    )

    write_csv(
        "position_attribute_outliers.csv",
        outliers,
        ["player_id", "player", "team", "position", "attribute",
         "value", "position_mean", "position_std_dev",
         "z_score", "direction"]
    )

    write_csv(
        "position_attribute_variation.csv",
        variation,
        ["position", "attribute", "player_count", "std_dev",
         "unique_values", "min", "max"]
    )

    # 6. Database summary
    print("\n" + "=" * 45)
    print("MVS ATTRIBUTE AUDIT SUMMARY")
    print("=" * 45)
    print(f"Audit date:       {datetime.now().isoformat(timespec='seconds')}")
    print(f"Total players:    {len(players)}")
    print(f"Unique IDs:       {len(ids)}")
    print(f"Positions:        {len(groups)}")
    print(f"Attributes:       {len(attributes)}")
    print(f"Data issues:      {len(issues)}")
    print(f"Statistical flags:{len(outliers)}")
    print(f"Position groups:  {len(groups)}")
    print("=" * 45)
    print("Audit completed.")

if __name__ == "__main__":
    main()
