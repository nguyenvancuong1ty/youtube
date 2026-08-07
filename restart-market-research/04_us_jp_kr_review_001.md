# Review 001 — US, Japan, South Korea

Capture date: 2026-08-06. Scope: current-year videos returned by 27 native-language search queries (three audience territories per market). A qualifying video has at least 100,000 views.

## Do not use the raw table as a market decision

`regionCode` only limits/ranks search results by availability. It does not prove where a video is watched. The first raw sample was contaminated by foreign-language videos and many sub-four-minute videos: for example, US search results included Hindi videos and South Korea results included English Shorts. Raw counts therefore remain in `market_territory_raw_summary.csv` only as an audit trail.

For the comparison below, retain only videos that are at least four minutes, report a matching native default-audio language, and have a channel whose first-public-upload scan completed. Missing audio-language is excluded rather than guessed. This is conservative; counts are lower bounds.

| Market | Viewer territory | Verified long videos | Channels | Median first-public-upload age | Winners under 12 months |
| --- | --- | ---: | ---: | ---: | ---: |
| US English | Psychology / human behavior | 29 | 23 | 12.2 months | 47.8% |
| US English | Hidden history / mysteries | 47 | 32 | 34.1 months | 27.6% |
| US English | Everyday science | 15 | 13 | 32.3 months | 30.8% |
| Japan | Psychology / human behavior | 15 | 11 | 25.7 months | 18.2% |
| Japan | Hidden history / mysteries | 33 | 25 | 47.5 months | 27.3% |
| Japan | Everyday science | 38 | 31 | 40.2 months | 14.3% |
| South Korea | Psychology / human behavior | 18 | 15 | 7.7 months | 64.3% |
| South Korea | Hidden history / mysteries | 47 | 20 | 34.5 months | 37.5% |
| South Korea | Everyday science | 50 | 18 | 45.6 months | 7.7% |

## Working market decision

1. **Launch in English for a global audience, with the US as the monetization target.** It is the only route here that does not demand native-level Japanese or Korean writing, narration, and cultural judgment. The sample also shows an unusually young winner cohort in English psychology.
2. **Keep Korean psychology as a monitoring benchmark, not the launch market.** Its new-channel rate is strongest, but the winning set is heavily local life-advice, Jung psychology, and relationship content. A non-native production would lose the local trust advantage.
3. **Deprioritize Japan.** Every validated territory has an older winner cohort and fewer young winners in this sample.

## Do not select generic psychology yet

The English psychology result validates demand and entry, but the leading titles skew toward broad traits, generations, relationships, and mental-health-adjacent claims. That territory is easy to copy, hard to differentiate, and carries a higher accuracy/monetization risk if research is weak. It should be a control group, not the default channel concept.

The more promising territory to investigate next is **English documentary explainers about hidden systems that shape ordinary life**: industrial history, infrastructure, materials, logistics, and overlooked technologies. It keeps the strong documentary curiosity of the history sample while avoiding generic “ancient mystery” and generic machine-compilation formats. This is a hypothesis, not a final niche selection.

## Evidence to inspect next

Use `review_candidates_with_metadata.csv` for manual review. Start with English, four-minutes-or-more videos, then:

1. Reject clips, TV-network uploads, movie uploads, and channels built on reused footage.
2. Verify the channel's first public upload and find its first three successful long videos.
3. Cluster videos by the *same viewer's next click*, not by keyword. Record a concrete viewer job: for example, “understand why an everyday system exists” rather than “history.”
4. Require at least 10 approved videos, five channels, and 30% of channels under 12 months before calling a viewer cluster open.

Useful early English channels to inspect, not endorse: Professor Historian (3.3-month first-upload age, 4.57M-view qualifying video), First Humans (11.6 months, 2.33M), The Hidden History Project (5.2 months, 594K), Big Brain Explains (9.3 months, 5.56M), and Apex Psychology (5.9 months, 2.71M). Their formats, source quality, copyright posture, and repeatability still need manual validation.
