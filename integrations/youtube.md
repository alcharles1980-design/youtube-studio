# YouTube Data API v3 (planned)

- **Id:** youtube · **Access:** API · **Plan:** free (quota) · **Owner project(s):** youtube-studio
- **Auth:** OAuth 2.0 (installed-app flow once, then a refresh token) · **Key location:** Supabase `app_config` rows `yt_client_id`, `yt_client_secret`, `yt_refresh_token` (to create). NEVER the value itself.
- **Base URLs:** https://www.googleapis.com/youtube/v3 · upload: https://www.googleapis.com/upload/youtube/v3/videos
- **Docs:** https://developers.google.com/youtube/v3/docs/videos/insert

## What we use it for
- Upload videos (resumable), set thumbnails, captions, schedule (`status.publishAt`), playlists; read analytics (YouTube Analytics API).

## Endpoints we use
| Endpoint | Purpose | Pagination | Rate limit | Notes |
|---|---|---|---|---|
| videos.insert | upload | — | quota-based | resumable upload; set `status.containsSyntheticMedia`, `selfDeclaredMadeForKids` |
| thumbnails.set | thumbnail | — | quota-based | channel must be phone-verified for custom thumbnails |
| captions.insert | captions | — | quota-based | |

## Gotchas (each one cost us time)
- Projects that have not passed YouTube's API compliance audit can only upload **private** videos. Apply for the audit as soon as the channel exists. **(No longer true since 2 Nov 2026: an unaudited project's upload is public unless the call sets `privacyStatus: private`. `channel/POLICY.md`, second read, point A. Uploading stays Albert's.)**
- Default quota 10,000 units a day; about 100 uploads a day (Dec 2026 docs). Check the console before batch work.

## Health check
`curl -s "https://www.googleapis.com/youtube/v3/channels?part=id&mine=true" -H "Authorization: Bearer $YT_ACCESS_TOKEN"` (access token minted from the refresh token)

## Handoff notes
- Nothing is set up yet: needs Albert's Google account, a Google Cloud project, OAuth consent screen and one sign-in.

## Changelog
- 2026-12-11: card added (planned)
