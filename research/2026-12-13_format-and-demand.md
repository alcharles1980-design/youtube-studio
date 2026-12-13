# Format and demand research: company, founder and money-disaster videos (13 Dec 2026)

Question: which topics, titles and thumbnails get the most views for a faceless channel explaining companies,
founders and investing? Result feeds `channel/CONTENT_GUIDE.md`. Data: `research/data/2026-12-13_format-scan/`.

## Standout findings
- **"Explained Like You're 5" works on brand-new channels.** Six channels all under ~3 months old (3-5K subscribers)
  had breakouts: Eraser Economics "Blackstone Explained Like You're 5" 346K in 20 days (346x its median, 15 videos on
  the channel); Backstory Scribbles "How Floyd Mayweather Lost $1 Billion, Explained Like You're 5" 615K in 6 days (246x).
- **"The ENTIRE History of X in N Minutes" works only on famous names.** CEOzoned: Coca-Cola 2.1M, NVIDIA 1.5M (5.6x),
  Buffett 929K (3.5x). Copies on Siemens, ASML, Microsoft: 100-900 views.
- **YouTube search is rising fastest for Warren Buffett (+511% in 4 weeks, after his death) and Anthropic (+77%)**;
  OpenAI +18%, NVIDIA +13%. Tesla is the most searched company checked but falling (-27%); NVIDIA is second.
  SpaceX about 10x Palantir and BlackRock (same Trends call). See "Correction" below.
- **All 10 top thumbnails are drawn, none are photos.**

## Method
| Step | Tool | Output |
|---|---|---|
| Outlier scan of 11 channels (last 40 uploads each) | `pipeline/research/ytr.py channels` (yt-dlp, no key) | competitors_established.csv, competitors_new_channels.csv |
| Format searches (6 phrases x 40 results), each video scored against its own channel | `ytr.py search` | search_*.csv |
| Topic demand and crowding (18 topics x 15 results) | `pipeline/research/comp.py` | topic_competition_and_trends.txt |
| YouTube search interest, 3 months | `ytr.py trends` (trendspy, gprop=youtube) | topic_competition_and_trends.txt |
| Breakout videos and competitor channels | vidIQ connector (outliers, similar channels, keyword research; 25 credits) | this file, sections below |
| Thumbnails of the top 10 | i.ytimg.com hqdefault images, viewed | thumbnails_top_a.jpg, thumbnails_top_b.jpg |

Scores: **outlier** = views / median of the 9 uploads before it on the same channel; **pace** = views per day /
the same 9 uploads' median views per day (fair to new videos). In `search` results the baseline is the median of the
channel's last 15 uploads, which inflates scores for older hits: use channel scans for exact ranks.

## Channels scanned (13 Dec 2026)
| Channel | Subs | Median views/video | Videos in last 90 days | Their views | Est. ad earnings* |
|---|---|---|---|---|---|
| Casual Finance (faceless) | 454K | 625,500 | 15 | 17.7M | $106K-$248K |
| Crayon Capital | 342K | 489,000 | 9 | 4.7M | $28K-$66K |
| CEOzoned | 46.9K | 73,000 | 16 | 5.9M | $35K-$83K |
| Money Legends | 78.9K | 8,450 | 34 | 2.0M | $12K-$28K |
| Bet-David Consulting | 46.6K | 10,000 | 40 | 0.68M | $4K-$10K |
| Backstory Scribbles (new) | 4.2K | 6,700 | 13 | 1.5M | $9K-$21K |
| Money Chuck (new) | n/a | 18,500 | 40 | 1.0M | $6K-$14K |
| Billionaire Files (new) | 4.1K | 1,950 | 26 | 0.79M | $5K-$11K |
| Eraser Economics (new) | n/a | 1,800 | 15 | 0.68M | $4K-$10K |
| Empire Theory (new) | 2.9K | 38,300 | 6 | 0.65M | $4K-$9K |
| Brand Anatomy (new) | 2.8K | 6,650 | 6 | 0.51M | $3K-$7K |
*Views of videos posted in the last 90 days x an assumed finance RPM of $6-$14 per 1,000 views. An estimate, not
their real income. Daniel Fredrik (Indonesian-language) was scanned and excluded.

## Best videos by outlier score (channel scans)
| Outlier | Pace | Views | Channel | Title |
|---|---|---|---|---|
| 346.0 | 501.7 | 346K | Eraser Economics | Blackstone Explained Like You're 5 |
| 246.0 | 410.0 | 615K | Backstory Scribbles | How Floyd Mayweather Lost $1 Billion, Explained Like You're 5 |
| 172.1 | 559.4 | 568K | Backstory Scribbles | The Uncle Nearest Scandal Explained Like You're 5 |
| 77.1 | 107.5 | 162K | Backstory Scribbles | How Carl Icahn Lost $25 Billion, Explained Like You're 5 |
| 46.6 | 69.9 | 345K | Money Legends | HP Charges $60 for Ink. China Found a $3 Fix. |
| 39.8 | 39.7 | 477K | Money Legends | VLC Is Taking Over Windows - And Microsoft Can't Stop It |
| 16.4 | 18.8 | 2.0M | Casual Finance | Brace For Impact. |
| 13.8 | 13.8 | 3.0M | Crayon Capital | The Great Depression Explained Like You're 5 |
| 7.6 | 11.1 | 2.5M | Crayon Capital | NVIDIA Explained Like You're 5 |
| 7.0 | 7.0 | 4.3M | Crayon Capital | The Wolf of Wall Street Scam Explained Like You're 5 |
| 5.6 | 11.5 | 1.5M | CEOzoned | The ENTIRE History of NVIDIA in 14 Minutes |
| 4.3 | 13.5 | 1.4M | Crayon Capital | The Rise of Anthropic Explained Like You're 5 |
| 3.5 | 7.1 | 929K | CEOzoned | The ENTIRE History of Warren Buffett in 13 Minutes |

## vidIQ findings (13 Dec 2026)
- Breakouts: "How to Build a Hidden Empire From $0 to $1B" (Curio Finance Explainer, 1.3K subs) 41K in 6 days, 210x,
  AI-labelled; "WeWork Burned $47 Billion" 7.2x on a 33-sub channel; Palantir "case study" 48.8K, 3.5x.
- CEOzoned: subscribers +210% and views +299% in 30 days (the closest match to our idea, growing fastest).
- Keywords: "how does this company make money animated" ~10K/month, competition 26/100. Broad terms ("stock market")
  are huge but mostly Indian and stock-tip audiences: not ours.

## Correction (13 Dec 2026, same day)
The first trends runs compared names in separate Google Trends calls with no shared anchor, and quoted 4-week changes
on tiny scores: OpenAI "+225%" (score 0.3), Anthropic "+213%" (0.4), Berkshire Hathaway "+150%" (0.1). Re-measured on
one scale anchored on NVIDIA (`pipeline/research/prevideo.py topics`, data `topics_one_scale.csv`): OpenAI +18%,
Anthropic +77%, Warren Buffett +511%, Berkshire Hathaway too low to measure. Tesla (73) is searched more than NVIDIA
(19.6). The tool now anchors every group and hides changes on scores below 0.5. Crowding counts also change with the
search wording (Costco 7 with "business model", 9 with "explained").

## Limits
- YouTube blocks full video-page requests from the cloud workspace ("confirm you're not a bot"), so the tool reads
  channel and search lists only: views are rounded (1.5M) and dates approximate ("3 weeks ago").
- Google Trends is relative interest within each group, not a search count.
- Earnings are an RPM assumption. Real RPM varies by audience country, topic and ad season.
- 11 channels and 6 search phrases: a snapshot, not the whole niche. Re-run monthly.

## Confidence
- Strong: famous names win, small names flop in the same format; ELI5 and ENTIRE History are the two leading
  formats; drawn thumbnails dominate (consistent across every channel scanned).
- Moderate: the topic shortlist (based on crowding counts and 4-week search trends, which move).
- Weak: earnings estimates (assumed RPM).
