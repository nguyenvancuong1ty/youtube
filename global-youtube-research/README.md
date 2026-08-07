# Global YouTube market-research kit

This kit is for finding a global, English-language niche from public YouTube data. It deliberately does not include Vietnam-specific terms or country scoring.

## Quick start

1. Create a Google Sheet with these tab names: Seeds, Channels, Videos, Snapshots, and Niche Scoring.
2. Import each CSV into its matching tab. Import niche_scoring.csv with Detect automatically as the separator so Google Sheets recognises the formulas.
3. In Seeds, retain 10-15 rows with status active for the first pilot.
4. Add a YouTube Data API key as an environment variable and run the scanner:

    export YOUTUBE_API_KEY='your-key-here'
    python3 scan_youtube.py --seeds 01_seed_keywords.csv --out-dir data --published-after 2026-02-04

The scanner collects up to 50 new and 50 recently popular videos for every active seed, then enriches the discovered channels and videos. Do not put a key in a CSV or commit it.

## What to analyse

An emerging winner is a channel that meets all of these:

- Fewer than 50,000 subscribers, or subscriber count unavailable.
- At least five relevant uploads in the sample.
- At least one long-form video published in the previous 180 days has 50,000+ views, or its median views_per_day for recent long-form videos is at least 3x the cluster median.
- Its format can be reproduced with original research, commentary, footage, diagrams, or demonstrations.

## Data-quality rules

- A channel's declared country is not a dependable measure of its audience geography. Do not use it to determine whether a niche is US-facing.
- channel_published_at is the account creation date, not necessarily the date its current content began.
- Subscriber counts may be hidden or rounded. Never score a niche on subscribers alone.
- Take a second snapshot after seven days. Growth between snapshots is more meaningful than views/day from one capture.
- Keep only English-language results. Classify by the intended viewer, not by the creator's location.

## Scoring workflow

1. Tag each video with a single niche cluster after manual review.
2. Exclude Shorts from the long-form watch-hour analysis; retain them only as discovery evidence.
3. Fill columns B-H in Niche Scoring. The rest is calculated automatically.
4. A niche is not eligible until it has 30 sampled channels, 100 sampled recent long-form videos, and three emerging winners.
5. Pilot the two highest eligible niches with three long videos each. Choose the niche with the best mix of click-through rate, average view duration, comments, and subscribers per 1,000 views.

After every scan, create the focused review queue and raw summary:

    python3 prepare_review.py --data-dir data --output-dir review

The default queue contains only long-form videos from the previous 90 days whose channel account was created in the previous 120 days and has no more than 10,000 subscribers. It is a triage list, not proof that the channel is new: manually approve English language, topical fit, originality, and the count of relevant uploads before marking an emerging winner.

For each Niche Scoring row, enter:

- sampled_channels: distinct manually approved English-language channels in that cluster.
- sampled_recent_long_videos: approved non-Shorts videos published in the last 180 days.
- emerging_winners: channels meeting the definition above, counted once only.
- median_views_per_day: the median from approved recent long-form videos, not their mean.
- top_3_channel_view_share: total views from the three largest sampled channels divided by total views for all sampled channels in the cluster. Lower concentration is better.
- monetization_safety_1_to_5: 5 means fully original, evergreen, advertiser-safe and easy to source; 1 means it relies on third-party clips, medical/financial claims, or unstable news.
- production_fit_1_to_5: 5 means your team can make 12 distinct, high-quality videos in 30 days; 1 means it requires expertise, travel, costly equipment, or long research cycles you do not have.

Demand uses percentile rank among the six clusters. Competition gives 100 points at a 30% top-three share, 0 points at 75% or more, and scales linearly in between. The weighted score is: 35% new-channel success, 25% demand, 20% competition, 10% safety, and 10% production fit.

The route for a 30-day monetisation attempt is 12 original long-form videos (8-12 minutes) plus 30-45 supporting Shorts. Shorts should direct viewers to connected long-form videos or playlists; Shorts Feed watch time does not count toward the 4,000 public-watch-hour route.
