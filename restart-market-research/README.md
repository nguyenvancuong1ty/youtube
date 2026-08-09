# New data collection pipeline

> Production work is tracked separately. To resume script/TTS and the 10-stage video flow in a new session, read [`../PIPELINE_COMMON.md`](../PIPELINE_COMMON.md), then [`../PIPELINE_STATE.md`](../PIPELINE_STATE.md).

This folder starts the market research again using the video-first and viewer-cluster-first method.

## 1. Create native-language queries

Fill 02_market_queries.csv. A row represents a discovery query, not a niche decision.

For each candidate viewer territory, write 3-5 natural search phrases in the language of the market. Have a native speaker or a high-quality local source check the query wording. Do not translate English terms word-for-word.

Keep the first run to at most 90 active query rows. The YouTube Data API default search quota is limited per day.

## 2. Run the video-first scan

    export YOUTUBE_API_KEY='your-key-here'
    python3 scan_market_openings.py --queries 02_market_queries.csv --markets 01_target_markets.csv --out-dir run_001 --published-after 2026-01-01

For every active query the script finds current-year videos, enriches them with public statistics, keeps videos at or above 100,000 views, traces each owner channel's upload playlist to its first observable public upload, and creates a manual-review sheet.

A search query never returns every relevant YouTube video. Treat its output as a structured sample. Broaden the query pack only after validating the first sample.

## 3. Review at video level

Open run_001/manual_viewer_review.csv.

For each row:

- Set include_in_analysis to TRUE only if it fits the market, language, and viewer territory.
- Reject compilations, translated/reused uploads, celebrity/news anomalies, and obvious mass-produced templates.
- Assign viewer_cluster by audience motivation, not by title topic.
- Write a short reason why the same viewer would watch another video in the cluster.

## 4. Summarise reviewed clusters

    python3 summarise_viewer_clusters.py --review run_001/manual_viewer_review.csv --out run_001/viewer_cluster_summary.csv

Use the summary only after manual review. The candidate that wins on raw data is not automatically the chosen niche.

## Outputs

- qualifying_videos.csv: public video data meeting the initial threshold.
- channel_first_upload.csv: first observable public upload for each owner channel.
- market_territory_raw_summary.csv: unreviewed diagnostic only.
- manual_viewer_review.csv: human validation and viewer clustering.
- viewer_cluster_summary.csv: the decision table after review.
