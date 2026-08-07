#!/usr/bin/env python3
"""Video-first YouTube market scan for finding open viewer territories."""
import argparse
import csv
import datetime as dt
import json
import os
import re
import statistics
import sys
import time
import urllib.parse
import urllib.request
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

API_ROOT = "https://www.googleapis.com/youtube/v3/"
DURATION_PATTERN = re.compile(r"^PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?$")


def api_get(resource, params, key):
    url = API_ROOT + resource + "?" + urllib.parse.urlencode({**params, "key": key})
    with urllib.request.urlopen(url, timeout=30) as response:
        return json.load(response)


def batches(values, size=50):
    for offset in range(0, len(values), size):
        yield values[offset:offset + size]


def read_csv(path):
    with path.open(newline="", encoding="utf-8-sig") as source:
        return list(csv.DictReader(source))


def write_csv(path, fields, rows):
    with path.open("w", newline="", encoding="utf-8") as target:
        writer = csv.DictWriter(target, fieldnames=fields, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def as_datetime(value):
    return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))


def duration_seconds(value):
    match = DURATION_PATTERN.match(value or "")
    if not match:
        return ""
    hours, minutes, seconds = (int(part or 0) for part in match.groups())
    return hours * 3600 + minutes * 60 + seconds


def truthy(value):
    return str(value).strip().lower() in {"true", "yes", "y", "1"}


def first_public_upload(uploads_playlist, key, max_pages):
    token = None
    earliest = None
    pages = 0
    while pages < max_pages:
        params = {"part": "snippet,contentDetails", "playlistId": uploads_playlist, "maxResults": 50}
        if token:
            params["pageToken"] = token
        data = api_get("playlistItems", params, key)
        pages += 1
        for item in data.get("items", []):
            published = item.get("contentDetails", {}).get("videoPublishedAt") or item.get("snippet", {}).get("publishedAt")
            if published and (earliest is None or published < earliest):
                earliest = published
        token = data.get("nextPageToken")
        if not token:
            break
        time.sleep(0.03)
    return earliest or "", pages, bool(token)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queries", type=Path, required=True)
    parser.add_argument("--markets", type=Path, required=True)
    parser.add_argument("--out-dir", type=Path, required=True)
    parser.add_argument("--published-after", required=True, help="YYYY-MM-DD")
    parser.add_argument("--view-threshold", type=int, default=100000)
    parser.add_argument("--max-search-calls", type=int, default=90)
    parser.add_argument("--max-playlist-pages", type=int, default=50)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--max-first-upload-channels", type=int, default=0, help="0 scans every qualifying channel; otherwise prioritize this many long-form, target-language candidates.")
    parser.add_argument("--market-id", action="append", help="Optional market ID; can be repeated")
    args = parser.parse_args()

    key = os.environ.get("YOUTUBE_API_KEY")
    if not key:
        sys.exit("Set YOUTUBE_API_KEY before running this script.")
    try:
        start = dt.date.fromisoformat(args.published_after)
    except ValueError:
        sys.exit("--published-after must be YYYY-MM-DD.")

    markets = {row["market_id"]: row for row in read_csv(args.markets) if truthy(row.get("active"))}
    queries = [row for row in read_csv(args.queries) if truthy(row.get("active"))]
    queries = [row for row in queries if row.get("market_id") in markets and row.get("query_text")]
    if args.market_id:
        requested_markets = set(args.market_id)
        queries = [row for row in queries if row["market_id"] in requested_markets]
    if not queries:
        sys.exit("No active query rows found.")
    if len(queries) > args.max_search_calls:
        sys.exit("Active queries exceed --max-search-calls. Split the run across days.")

    def run_search(query):
        market = markets[query["market_id"]]
        return query, api_get("search", {
            "part": "snippet",
            "q": query["query_text"],
            "type": "video",
            "order": "viewCount",
            "publishedAfter": args.published_after + "T00:00:00Z",
            "maxResults": 50,
            "regionCode": market["region_code"],
            "relevanceLanguage": market["language_code"],
            "safeSearch": "moderate",
        }, key)

    discovered = {}
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = {executor.submit(run_search, query): query for query in queries}
        for index, future in enumerate(as_completed(futures), start=1):
            query, data = future.result()
            market = markets[query["market_id"]]
            print("Search {}/{}: {} / {}".format(index, len(queries), market["market_name"], query["viewer_territory"]), file=sys.stderr)
            for item in data.get("items", []):
                video_id = item.get("id", {}).get("videoId")
                if not video_id:
                    continue
                record = discovered.setdefault(video_id, {"query_ids": set(), "market_territories": set()})
                record["query_ids"].add(query["query_id"])
                record["market_territories"].add(query["market_id"] + "|" + query["viewer_territory"])

    videos = {}
    for group in batches(list(discovered)):
        data = api_get("videos", {"part": "snippet,statistics,contentDetails", "id": ",".join(group)}, key)
        videos.update({item["id"]: item for item in data.get("items", [])})

    now = dt.datetime.now(dt.timezone.utc)
    qualifying = []
    channel_ids = set()
    for video_id, discovery in discovered.items():
        item = videos.get(video_id)
        if not item:
            continue
        stats = item.get("statistics", {})
        views = int(stats.get("viewCount", 0))
        snippet = item["snippet"]
        published = snippet.get("publishedAt", "")
        if views < args.view_threshold or not published:
            continue
        published_at = as_datetime(published)
        if published_at.date() < start:
            continue
        age_days = max(1, (now - published_at).total_seconds() / 86400)
        channel_id = snippet["channelId"]
        content = item.get("contentDetails", {})
        duration = content.get("duration", "")
        length_seconds = duration_seconds(duration)
        channel_ids.add(channel_id)
        qualifying.append({
            "video_id": video_id,
            "video_url": "https://www.youtube.com/watch?v=" + video_id,
            "channel_id": channel_id,
            "channel_title": snippet["channelTitle"],
            "title": snippet["title"],
            "published_at": published,
            "view_count": views,
            "like_count": stats.get("likeCount", ""),
            "comment_count": stats.get("commentCount", ""),
            "views_per_day_observed": round(views / age_days, 2),
            "duration_iso8601": duration,
            "duration_seconds": length_seconds,
            "video_length_bucket": "under_4_minutes" if length_seconds != "" and length_seconds < 240 else "4_minutes_or_more",
            "default_audio_language": snippet.get("defaultAudioLanguage", ""),
            "default_language": snippet.get("defaultLanguage", ""),
            "query_ids": "|".join(sorted(discovery["query_ids"])),
            "market_territories": ";;".join(sorted(discovery["market_territories"])),
            "captured_at": now.replace(microsecond=0).isoformat(),
        })

    channels = {}
    for group in batches(sorted(channel_ids)):
        data = api_get("channels", {
            "part": "snippet,statistics,contentDetails",
            "id": ",".join(group),
            "maxResults": 50,
        }, key)
        channels.update({item["id"]: item for item in data.get("items", [])})

    def first_upload_priority(video):
        language = (video.get("default_audio_language") or "").lower()
        english_or_unknown = not language or language == "en" or language.startswith("en-")
        long_form = video.get("video_length_bucket") == "4_minutes_or_more"
        return (1 if long_form and english_or_unknown else 0, float(video["views_per_day_observed"]))

    ranked_channel_ids = sorted(
        channel_ids,
        key=lambda channel_id: max(first_upload_priority(video) for video in qualifying if video["channel_id"] == channel_id),
        reverse=True,
    )
    if args.max_first_upload_channels:
        first_upload_channel_ids = set(ranked_channel_ids[:args.max_first_upload_channels])
    else:
        first_upload_channel_ids = set(ranked_channel_ids)

    def build_channel_row(channel_id, item):
        snippet = item["snippet"]
        stats = item.get("statistics", {})
        uploads = item.get("contentDetails", {}).get("relatedPlaylists", {}).get("uploads")
        first_upload, pages, incomplete = ("", 0, False)
        status = "NOT_SCANNED_PRIORITY_LIMIT"
        if channel_id in first_upload_channel_ids and uploads:
            first_upload, pages, incomplete = first_public_upload(uploads, key, args.max_playlist_pages)
            status = "INCOMPLETE_MAX_PAGES" if incomplete else "COMPLETE"
        first_age_days = ""
        if first_upload:
            first_age_days = round((now - as_datetime(first_upload)).total_seconds() / 86400, 1)
        return {
            "channel_id": channel_id,
            "channel_url": "https://www.youtube.com/channel/" + channel_id,
            "channel_title": snippet["title"],
            "declared_country": snippet.get("country", ""),
            "subscriber_count": stats.get("subscriberCount", ""),
            "total_view_count": stats.get("viewCount", ""),
            "video_count": stats.get("videoCount", ""),
            "first_public_upload_at": first_upload,
            "first_public_upload_age_days": first_age_days,
            "upload_playlist_pages_scanned": pages,
            "first_upload_scan_incomplete": "TRUE" if incomplete else "FALSE",
            "first_upload_scan_status": status,
        }

    channel_rows = []
    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        futures = [executor.submit(build_channel_row, channel_id, item) for channel_id, item in channels.items()]
        for future in as_completed(futures):
            channel_rows.append(future.result())

    channel_lookup = {row["channel_id"]: row for row in channel_rows}
    raw_groups = defaultdict(list)
    review_rows = []
    for video in qualifying:
        for key_value in video["market_territories"].split(";;"):
            market_id, territory = key_value.split("|", 1)
            raw_groups[(market_id, territory)].append(video)
            channel = channel_lookup.get(video["channel_id"], {})
            review_rows.append({
                **video,
                "market_id": market_id,
                "market_name": markets[market_id]["market_name"],
                "market_language": markets[market_id]["language_name"],
                "first_public_upload_at": channel.get("first_public_upload_at", ""),
                "first_public_upload_age_days": channel.get("first_public_upload_age_days", ""),
                "first_upload_scan_status": channel.get("first_upload_scan_status", ""),
                "market_language_approved": "",
                "video_fit_approved": "",
                "originality_risk": "",
                "viewer_cluster": "",
                "viewer_job_to_be_done": "",
                "same_viewer_evidence": "",
                "include_in_analysis": "",
                "review_notes": "",
            })

    summary_rows = []
    for (market_id, territory), videos_in_group in sorted(raw_groups.items()):
        channel_ids_in_group = sorted({row["channel_id"] for row in videos_in_group})
        ages = [float(channel_lookup[cid]["first_public_upload_age_days"]) for cid in channel_ids_in_group if channel_lookup[cid].get("first_public_upload_age_days") not in {"", None}]
        under_year = sum(age < 365 for age in ages)
        summary_rows.append({
            "market_id": market_id,
            "market_name": markets[market_id]["market_name"],
            "market_language": markets[market_id]["language_name"],
            "viewer_territory_retrieval_label": territory,
            "qualifying_videos_raw": len(videos_in_group),
            "winning_channels_raw": len(channel_ids_in_group),
            "winning_channels_with_age_scan": len(ages),
            "median_first_public_upload_age_months_raw": round(statistics.median(ages) / 30.44, 1) if ages else "",
            "winning_channels_under_12_months_raw": under_year,
            "pct_winning_channels_under_12_months_raw": round(under_year / len(ages) * 100, 1) if ages else "",
            "youngest_winning_channel_age_months_raw": round(min(ages) / 30.44, 1) if ages else "",
            "manual_review_required": "TRUE",
        })

    args.out_dir.mkdir(parents=True, exist_ok=True)
    write_csv(args.out_dir / "qualifying_videos.csv", list(qualifying[0].keys()) if qualifying else ["video_id"], qualifying)
    write_csv(args.out_dir / "channel_first_upload.csv", list(channel_rows[0].keys()) if channel_rows else ["channel_id"], channel_rows)
    write_csv(args.out_dir / "market_territory_raw_summary.csv", list(summary_rows[0].keys()) if summary_rows else ["market_id"], summary_rows)
    review_fields = list(review_rows[0].keys()) if review_rows else ["video_id"]
    write_csv(args.out_dir / "manual_viewer_review.csv", review_fields, review_rows)
    print("Wrote {} qualifying videos, {} channels, and {} review rows to {}".format(len(qualifying), len(channel_rows), len(review_rows), args.out_dir))


if __name__ == "__main__":
    main()
