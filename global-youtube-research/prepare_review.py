#!/usr/bin/env python3
"""Create a focused manual-review queue and raw cluster summary from scanner output."""
import argparse
import csv
import datetime as dt
import statistics
from collections import defaultdict
from pathlib import Path


def read(path):
    with path.open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source))


def write(path, headers, rows):
    with path.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def number(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data-dir", type=Path, default=Path("data"))
    parser.add_argument("--output-dir", type=Path, default=Path("review"))
    parser.add_argument("--newer-than-days", type=int, default=120, help="Maximum channel-account age")
    parser.add_argument("--video-newer-than-days", type=int, default=90, help="Maximum video age")
    parser.add_argument("--max-subscribers", type=int, default=10000)
    args = parser.parse_args()

    today = dt.datetime.now(dt.timezone.utc)
    channel_cutoff = today - dt.timedelta(days=args.newer_than_days)
    video_cutoff = today - dt.timedelta(days=args.video_newer_than_days)
    channels = {row["channel_id"]: row for row in read(args.data_dir / "channels.csv")}
    videos = read(args.data_dir / "videos.csv")
    args.output_dir.mkdir(parents=True, exist_ok=True)

    queue = []
    groups = defaultdict(list)
    for video in videos:
        channel = channels.get(video["channel_id"])
        if not channel:
            continue
        video_published = dt.datetime.fromisoformat(video["published_at"].replace("Z", "+00:00"))
        clusters = video["niche_cluster"].split("|")
        for cluster in clusters:
            groups[cluster].append(video)
        created = dt.datetime.fromisoformat(channel["channel_published_at"].replace("Z", "+00:00"))
        if video["is_short"] == "TRUE" or created < channel_cutoff or video_published < video_cutoff or number(channel["subscriber_count"]) > args.max_subscribers:
            continue
        queue.append({
            "priority": 0,
            "video_url": video["video_url"],
            "niche_cluster": video["niche_cluster"],
            "seed_id": video["seed_id"],
            "title": video["title"],
            "published_at": video["published_at"],
            "duration_seconds": video["duration_seconds"],
            "view_count": video["view_count"],
            "views_per_day": video["views_per_day"],
            "channel_url": channel["channel_url"],
            "channel_title": channel["channel_title"],
            "subscriber_count": channel["subscriber_count"],
            "channel_published_at": channel["channel_published_at"],
            "english_approved": "",
            "topic_approved": "",
            "originality_approved": "",
            "relevant_uploads_seen": "",
            "emerging_winner": "",
            "review_notes": "",
        })
    queue.sort(key=lambda row: float(row["views_per_day"] or 0), reverse=True)
    for rank, row in enumerate(queue, start=1):
        row["priority"] = rank

    summary = []
    for cluster, rows in sorted(groups.items()):
        longs = [row for row in rows if row["is_short"] == "FALSE"]
        unique_channels = {row["channel_id"] for row in rows}
        channel_views = defaultdict(int)
        for row in rows:
            channel_views[row["channel_id"]] += number(row["view_count"])
        total_views = sum(channel_views.values())
        top_three_share = sum(sorted(channel_views.values(), reverse=True)[:3]) / total_views if total_views else 0
        vpds = sorted(float(row["views_per_day"] or 0) for row in longs)
        new_under_cap = [
            cid for cid in unique_channels
            if channels[cid]["channel_published_at"] >= channel_cutoff.isoformat().replace("+00:00", "Z")
            and number(channels[cid]["subscriber_count"]) <= args.max_subscribers
        ]
        summary.append({
            "niche_cluster": cluster,
            "raw_channels": len(unique_channels),
            "raw_videos": len(rows),
            "raw_recent_long_videos": len(longs),
            "raw_shorts": len(rows) - len(longs),
            "raw_median_views_per_day_long": round(statistics.median(vpds), 2) if vpds else 0,
            "raw_top_3_channel_view_share": round(top_three_share, 4),
            "new_channels_under_sub_cap": len(new_under_cap),
            "manual_review_required": "YES",
        })

    queue_headers = ["priority", "video_url", "niche_cluster", "seed_id", "title", "published_at", "duration_seconds", "view_count", "views_per_day", "channel_url", "channel_title", "subscriber_count", "channel_published_at", "english_approved", "topic_approved", "originality_approved", "relevant_uploads_seen", "emerging_winner", "review_notes"]
    summary_headers = ["niche_cluster", "raw_channels", "raw_videos", "raw_recent_long_videos", "raw_shorts", "raw_median_views_per_day_long", "raw_top_3_channel_view_share", "new_channels_under_sub_cap", "manual_review_required"]
    write(args.output_dir / "long_form_review_queue.csv", queue_headers, queue)
    write(args.output_dir / "raw_cluster_summary.csv", summary_headers, summary)
    print("Wrote {} review rows and {} cluster summaries to {}".format(len(queue), len(summary), args.output_dir))


if __name__ == "__main__":
    main()
