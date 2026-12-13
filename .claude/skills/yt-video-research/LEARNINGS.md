# yt-video-research learnings

- 2026-12-13: Built. Per-video yt-dlp fetches hit YouTube's bot check from the cloud, so the tools read list pages only (youtubetab:approximate_date for dates).
- 2026-12-13: Google Trends is relative inside one call. Grouping by 5 with no shared anchor gave OpenAI +225% on a 0.3 base; on one anchored scale it was +18%. prevideo.py now anchors every group on the first name and hides changes below 0.5 interest.
- 2026-12-13: An empty yt-dlp search is a failed request, not zero demand (Apple, Berkshire showed 0). prevideo.py retries once and labels NO DATA.
- 2026-12-13: Broad topic searches return big-media videos with photo thumbnails (Bloomberg, CNBC, podcasts). Judge thumbnails on faceless drawn-style winners; we never use photos (R6).
