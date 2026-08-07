#!/usr/bin/env python3
"""Summarise manually approved YouTube videos by the viewer cluster they serve."""
import argparse
import csv
import statistics
from collections import defaultdict
from pathlib import Path


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as source:
        return list(csv.DictReader(source))


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def truthy(value):
    return str(value).strip().lower() in {"true", "yes", "y", "1"}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--review", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()

    rows = [
        row for row in read_csv(args.review)
        if truthy(row.get("include_in_analysis")) and row.get("viewer_cluster", "").strip()
    ]
    groups = defaultdict(list)
    for row in rows:
        groups[(row["market_id"], row["market_name"], row["market_language"], row["viewer_cluster"].strip())].append(row)

    output = []
    for key, group in sorted(groups.items()):
        channel_ids = {row["channel_id"] for row in group}
        ages_by_channel = {}
        for row in group:
            if row.get("first_public_upload_age_days"):
                ages_by_channel[row["channel_id"]] = float(row["first_public_upload_age_days"])
        ages = list(ages_by_channel.values())
        under_year = sum(age < 365 for age in ages)
        eligible = (
            len(group) >= 10
            and len(channel_ids) >= 5
            and bool(ages)
            and under_year / len(ages) >= 0.30
        )
        output.append({
            "market_id": key[0],
            "market_name": key[1],
            "market_language": key[2],
            "viewer_cluster": key[3],
            "approved_qualifying_videos": len(group),
            "approved_winning_channels": len(channel_ids),
            "median_channel_age_months": round(statistics.median(ages) / 30.44, 1) if ages else "",
            "winning_channels_under_12_months": under_year,
            "pct_winning_channels_under_12_months": round(under_year / len(ages) * 100, 1) if ages else "",
            "youngest_channel_age_months": round(min(ages) / 30.44, 1) if ages else "",
            "pilot_eligible_by_evidence_gate": "YES" if eligible else "NO",
            "next_action": "Validate format and make three pilots" if eligible else "Collect or review more evidence",
        })
    fields = [
        "market_id", "market_name", "market_language", "viewer_cluster",
        "approved_qualifying_videos", "approved_winning_channels",
        "median_channel_age_months", "winning_channels_under_12_months",
        "pct_winning_channels_under_12_months", "youngest_channel_age_months",
        "pilot_eligible_by_evidence_gate", "next_action",
    ]
    write_csv(args.out, fields, output)
    print("Wrote {} viewer-cluster summaries to {}".format(len(output), args.out))


if __name__ == "__main__":
    main()

