# pipeline/research: free YouTube research tools (no API keys)

Built 13 Dec 2026 as a free alternative to vidIQ for outliers, trends and earnings estimates.
Used by the `yt-video-research` skill (the research gate before every new video) and `channel/CONTENT_GUIDE.md` section 7.

## Install
```bash
pip install -r pipeline/research/requirements.txt   # yt-dlp, trendspy (add --break-system-packages in a cloud sandbox)
```

## Commands
| Command | What it does |
|---|---|
| `python3 ytr.py channels @A @B UCxxxx --n 40` | Outlier scan of each channel's last N uploads, one combined table, plus 90-day earnings estimate per channel |
| `python3 ytr.py channel @A` | Same for one channel |
| `python3 ytr.py search "explained like you're 5 company" --n 40` | Top N search results, each scored against its own channel's last 15 uploads |
| `python3 ytr.py trends "nvidia" "spacex" ...` | YouTube search interest, 3 months, up to 5 terms (relative 0-100) and 4-week change |
| `python3 comp.py "enron explained" "madoff explained" ...` | Demand and crowding per topic: how many of the top 15 have 500K+ views |
| `python3 prevideo.py topics "nvidia" "spacex ipo" ...` | Step 1 of the skill: demand + YouTube search interest on ONE scale (first name = anchor), with a verdict per topic |
| `python3 prevideo.py study <slug> "query" ...` | Steps 2-4: winning titles (formula tags), thumbnail contact sheet, lengths, watchlist and research.md skeleton in content/<slug>/research/ |
| `--rpm 6-14` | Change the earnings RPM range (default $6-$14 per 1,000 views) |

Channels: pass a handle (`@CEOzoned`) or a channel ID (`UC...`). Results go to `out/` (set `YTR_OUT` to change):
a CSV per run and a `.swipe.json` in the `yt-viral` skill's `swipe.py` input format.

## Scores
- **outlier** = views / median views of the 9 uploads before it on the same channel.
- **pace** = views per day / median views per day of those 9 (use for videos under ~60 days old).
- **est $** = views x RPM range / 1,000. An assumption, not real earnings.

## Known limits
- From cloud servers YouTube blocks full video pages ("confirm you're not a bot"), so the tools read list pages only:
  views rounded (1.5M), dates approximate ("1 month ago" = 29-30 days). On a home connection the same commands work.
- `search` scores use the channel's recent uploads as the baseline, which inflates older hits. Use `channels` for ranks.
- Subscriber counts are sometimes missing from list pages (shown as "?").
- Google Trends is rate-limited and relative inside one call. `ytr.py trends` compares one group of up to 5; `prevideo.py topics` puts any number of names on one scale (anchored on the first) and hides changes on scores below 0.5.
- Tested 13 Dec 2026 with yt-dlp 2026.12.12 and trendspy 0.1.6 (11 channels in about 50 s; 18 topics in about 2 min).

## Copy in the skill
`.claude/skills/yt-video-research/scripts/` holds a copy of these scripts for the claude.ai account skill. Change both together and rebuild the package: `bash scripts/package_skill.sh yt-video-research`.

## Reading inside a video: `watch_notes.py` (14 Dec 2026; repo only)
The tools above read YouTube's list pages. YouTube blocks full video pages from a cloud workspace (HTTP 429 and 403,
seen again on 14 Dec 2026), so a video's content is read by the watch tool (setup: `projects/youtube-studio/RUNBOOK.md`;
the Gemini engine watches the public video itself).
```bash
python3 pipeline/research/watch_notes.py plan research/structure/sample_A.csv --out research/structure/notes/A
python3 pipeline/research/watch_notes.py run  research/structure/sample_A.csv --out research/structure/notes/A   # --ask structure (default) | notes
python3 pipeline/research/watch_notes.py selftest
```
- The free allowance is **20 requests a day**, renewed at midnight Pacific time. The runner stops cleanly when it is
  used up and picks up where it stopped; a finished part is never asked for again.
- Parts are up to ten minutes (`--part`, 60 to 900 seconds); a whole video in one call times out.
- The notes are a timed log in the model's own words, not a transcript, and are never quoted in a script (rule R9).
- It replaces the old watch runner in research/video-notes (watchrun.py: fixed paths; removed on 14 Dec 2026). It is not copied into the
  account skill: the watch tool exists only in the repo's workspace.
