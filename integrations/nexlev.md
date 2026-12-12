# NexLev (YouTube niche analytics)

- **Id:** nexlev · **Access:** MCP connector · **Plan:** free · **Owner project(s):** youtube-studio
- **Auth:** connector sign-in on claude.ai · **Key location:** the connector. NEVER a value.
- **Docs:** https://www.nexlev.io

## What we use it for
- Niche research: channel revenue/RPM estimates, outlier videos, faceless channels, channel creation dates.

## Tools that work on the free plan (tested 10 Dec 2026)
faceless_outliers_videos · search_niche_finder_channels (**5 calls per 24 hours**) · youtube_channel_outliers ·
get_video_transcript · get_video_rpm · youtube_search · get_niche_finder_categories
Blocked on free: video_lab_idea_engine, extract_video_frames_for_editing_animation_and_camera_style.

## Gotchas (each one cost us time)
- The 5-a-day niche-finder limit: plan searches before calling (use broad queries with numeric filters).
- Revenue figures are AdSense estimates only (no sponsors or affiliates).
- Category ids: investing 58, personal finance 145 and 57, crypto 67, real estate 61.

## Health check
Call `get_niche_finder_categories` (free, no quota).

## Changelog
- 2026-12-11: card added (connected 10 Dec 2026)
