#!/usr/bin/env python3
"""Collect public YouTube Data API metadata for global niche research."""
import argparse
import csv
import datetime as dt
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

API = "https://www.googleapis.com/youtube/v3/"


def get(resource, params, key):
    url = API + resource + "?" + urllib.parse.urlencode({**params, "key": key})
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.load(response)


def batches(items, size=50):
    for start in range(0, len(items), size):
        yield items[start:start + size]


def seconds(iso_duration):
    match = re.fullmatch(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso_duration or "")
    if not match:
        return 0
    hours, minutes, secs = (int(value or 0) for value in match.groups())
    return hours * 3600 + minutes * 60 + secs


def write(path, headers, rows):
    with path.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=Path, default=Path("01_seed_keywords.csv"))
    parser.add_argument("--out-dir", type=Path, default=Path("data"))
    parser.add_argument("--published-after", required=True, help="YYYY-MM-DD, normally 180 days ago")
    args = parser.parse_args()
    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        sys.exit("Set YOUTUBE_API_KEY before running this script.")
    try:
        dt.date.fromisoformat(args.published_after)
    except ValueError:
        sys.exit("--published-after must be YYYY-MM-DD.")

    with args.seeds.open(newline="", encoding="utf-8-sig") as source:
        seeds = [row for row in csv.DictReader(source) if row["status"].lower() == "active"]
    discovered = {}
    for seed in seeds:
        for order in ("date", "viewCount"):
            print("Searching " + seed["seed_id"] + " (" + order + ")...", file=sys.stderr)
            result = get("search", {
                "part": "snippet", "q": seed["seed_keyword"], "type": "video",
                "order": order, "maxResults": 50, "publishedAfter": args.published_after + "T00:00:00Z",
                "relevanceLanguage": "en", "regionCode": "US", "safeSearch": "moderate",
            }, key)
            for item in result.get("items", []):
                video_id = item["id"].get("videoId")
                if video_id:
                    entry = discovered.setdefault(video_id, {"seed_ids": set(), "clusters": set()})
                    entry["seed_ids"].add(seed["seed_id"])
                    entry["clusters"].add(seed["niche_cluster"])
            time.sleep(0.1)

    videos = {}
    for group in batches(list(discovered)):
        result = get("videos", {"part": "snippet,statistics,contentDetails", "id": ",".join(group)}, key)
        videos.update({item["id"]: item for item in result.get("items", [])})

    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()
    video_rows, channel_ids = [], set()
    for video_id, tags in discovered.items():
        item = videos.get(video_id)
        if not item:
            continue
        snippet, stats = item["snippet"], item.get("statistics", {})
        published = dt.datetime.fromisoformat(snippet["publishedAt"].replace("Z", "+00:00"))
        age = max(1, (dt.datetime.now(dt.timezone.utc) - published).total_seconds() / 86400)
        duration = seconds(item.get("contentDetails", {}).get("duration"))
        channel_ids.add(snippet["channelId"])
        video_rows.append({
            "video_id": video_id, "video_url": "https://www.youtube.com/watch?v=" + video_id,
            "channel_id": snippet["channelId"], "channel_title": snippet["channelTitle"],
            "seed_id": "|".join(sorted(tags["seed_ids"])), "niche_cluster": "|".join(sorted(tags["clusters"])),
            "title": snippet["title"], "published_at": snippet["publishedAt"], "duration_seconds": duration,
            "is_short": "TRUE" if duration <= 180 else "FALSE", "view_count": stats.get("viewCount", 0),
            "like_count": stats.get("likeCount", ""), "comment_count": stats.get("commentCount", ""),
            "views_per_day": round(int(stats.get("viewCount", 0)) / age, 2), "title_pattern": "",
            "thumbnail_pattern": "", "hook_type": "", "language": "English (review)",
            "reused_content_risk": "", "topic_fit": "", "review_status": "new", "notes": "",
        })

    channels = {}
    for group in batches(sorted(channel_ids)):
        result = get("channels", {"part": "snippet,statistics", "id": ",".join(group)}, key)
        channels.update({item["id"]: item for item in result.get("items", [])})

    channel_rows = []
    for channel_id, item in channels.items():
        snippet, stats = item["snippet"], item.get("statistics", {})
        matched = [row for row in video_rows if row["channel_id"] == channel_id]
        channel_rows.append({
            "channel_id": channel_id, "channel_url": "https://www.youtube.com/channel/" + channel_id,
            "channel_title": snippet["title"], "channel_published_at": snippet["publishedAt"],
            "declared_country": snippet.get("country", ""), "subscriber_count": stats.get("subscriberCount", ""),
            "total_view_count": stats.get("viewCount", 0), "video_count": stats.get("videoCount", 0),
            "seed_ids": "|".join(sorted({value for row in matched for value in row["seed_id"].split("|")})),
            "niche_cluster": "|".join(sorted({value for row in matched for value in row["niche_cluster"].split("|")})),
            "primary_language": "English (review)", "production_format": "", "originality_risk": "",
            "first_seen_at": now, "last_seen_at": now, "review_status": "new", "notes": "",
        })

    args.out_dir.mkdir(parents=True, exist_ok=True)
    write(args.out_dir / "channels.csv", ["channel_id", "channel_url", "channel_title", "channel_published_at", "declared_country", "subscriber_count", "total_view_count", "video_count", "seed_ids", "niche_cluster", "primary_language", "production_format", "originality_risk", "first_seen_at", "last_seen_at", "review_status", "notes"], channel_rows)
    write(args.out_dir / "videos.csv", ["video_id", "video_url", "channel_id", "channel_title", "seed_id", "niche_cluster", "title", "published_at", "duration_seconds", "is_short", "view_count", "like_count", "comment_count", "views_per_day", "title_pattern", "thumbnail_pattern", "hook_type", "language", "reused_content_risk", "topic_fit", "review_status", "notes"], video_rows)
    write(args.out_dir / "video_snapshots.csv", ["snapshot_at", "video_id", "view_count", "like_count", "comment_count", "days_since_published", "views_per_day", "delta_views_since_previous", "delta_days_since_previous", "views_per_day_since_previous", "notes"], [{
        "snapshot_at": now, "video_id": row["video_id"], "view_count": row["view_count"],
        "like_count": row["like_count"], "comment_count": row["comment_count"], "days_since_published": "",
        "views_per_day": row["views_per_day"], "delta_views_since_previous": "",
        "delta_days_since_previous": "", "views_per_day_since_previous": "", "notes": "initial snapshot",
    } for row in video_rows])
    print("Wrote {} channels and {} videos to {}".format(len(channel_rows), len(video_rows), args.out_dir))


if __name__ == "__main__":
    main()

