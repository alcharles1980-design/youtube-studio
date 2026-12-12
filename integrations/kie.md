# Kie.ai (AI video and image models, cheap reseller)

- **Id:** kie · **Access:** API · **Plan:** prepaid credits (1 credit = $0.005) · **Owner project(s):** youtube-studio
- **Auth:** `Authorization: Bearer` · **Key location:** workspace file `~/.config/kie/kie.env` (`KIE_API_KEY`); move to Supabase `app_config.kie_api_key`. NEVER the value itself.
- **Base URLs:** https://api.kie.ai
- **Docs:** https://docs.kie.ai

## What we use it for
- Realistic clips: Seedance 2 / 2 Fast (ByteDance), also Kling, Veo, Wan, image models.

## Endpoints we use
| Endpoint | Purpose | Pagination | Rate limit | Notes |
|---|---|---|---|---|
| POST /api/v1/jobs/createTask | start a job `{"model":..., "input":{...}}` | — | — | `bytedance/seedance-2-fast`: prompt, resolution, aspect_ratio, duration, generate_audio |
| GET /api/v1/jobs/recordInfo?taskId= | poll | — | — | video URL in `resultJson.resultUrls[0]` |
| GET /api/v1/chat/credit | balance | — | — | free |

## Gotchas (each one cost us time)
- A job fails with "Credits insufficient" before it starts: check the balance first (11 Dec 2026: 21.5 credits = $0.11 left).
- Seedance 2 Fast 480p, 5 s = 58.5 credits ($0.29). 720p costs more; a 60 s Reel ≈ $8-12 at 720p.
- Prompts: it may ignore camera angle and colour words (ganache test came out milk chocolate at ~60°); name both twice.

## Health check
`curl -s https://api.kie.ai/api/v1/chat/credit -H "Authorization: Bearer $KIE_API_KEY"`

## Handoff notes
- Client: `pipeline/kie_client.py`. The key was pasted in chat on 10 Dec 2026: rotate it when moving it to Supabase.

## Changelog
- 2026-12-11: card added
