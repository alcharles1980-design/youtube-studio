# Archive: automatic memory lines moved out of MEMORY.md (oldest first; `scripts/learn.py`)

Read this with `memory/MEMORY.md`. A line is moved here only to keep MEMORY.md under its 150-line limit; it is still a working lesson.
`memory/MEMORY.md` points here in its first lines, and the agents' reading order names both files. The moved lines follow the rule below.
---
- 2026-12-10 · A time-based 'retro since N minutes' gate is bypassed by committing; gate on a content fingerprint instead _(main, claude-opus-5-5)_
- 2026-12-10 · Supabase RLS with no policies returns 0 rows to anon, so health checks need a server-side read key _(main, claude-opus-5-5)_
- 2026-12-10 · GitHub Actions: a step's own env is not visible to its if: condition; set it at job level _(main, claude-opus-5-5)_
- 2026-12-10 · Guardrail scanners must exclude their own rule files and test fixtures, or the repo cannot commit itself _(main, claude-opus-5-5)_
- 2026-12-10 · .env.example must be allowed by secrets-file rules; only real .env files are secret _(main, claude-opus-5-5)_
- 2026-12-10 · Check each repo's real visibility (list_repos) before choosing install flags; positive-minds-cms and recipe-studio are public _(session/post-push, claude-opus-5-5)_
- 2026-12-10 · In Claude cloud sessions the GitHub API is authenticated by the session proxy for attached repos: use curl, not gh (its GH_TOKEN is invalid); no PAT needed _(session/post-push, claude-opus-5-5)_
- 2026-12-10 · Shallow clones don't track other branches: fetch with 'origin BR:BR' and widen remote.origin.fetch before switching _(session/post-push, claude-opus-5-5)_
- 2026-12-10 · Workflows that write to other repos must be manual-only until the pilot passes, and skip quietly when their token is missing _(session/post-push, claude-opus-5-5)_
- 2026-12-10 · Shell: bash -n checks only the FIRST file; an apostrophe inside a double-quoted ${var:+word} breaks parsing; nested heredocs with the same end marker cut the outer one short; xargs breaks on apostrophes (use sed)
- 2026-12-10 · Mature repos already have their own handover/decisions/learning: map them (adapter) rather than adding copies _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · Tests that read gitignored build outputs fail in a fresh clone: render first in CI or skip clearly _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · Installs must not carry the template's own state (skill backlog, decisions, feeds) into a new repo _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · gitleaks-action: on pull_request needs pull-requests: read (else 'Resource not accessible'); on push/PR it scans only that push's commits, so schedule a full-history scan _(v5.2-adapter)_
- 2026-12-10 · Opt-in workflows must skip quietly when their secret is missing (seen twice: sync and claude-review) _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-10 · git core.hooksPath is per-clone config, not committed: switch it on at session start or fresh clones run without guardrails _(v5.2-adapter, claude-opus-5-5)_
- 2026-12-12 · Upstream yt-* skills read ~/.claude/youtube/voice.md; repo keeps channel/voice.md, so run scripts/sync_voice.sh in a fresh workspace _(agent-team-setup, claude-opus-5-5)_
- 2026-12-12 · A repo made from the template carries every other project's charters, feeds and cards; strip them in the first setup commit _(agent-team-setup, claude-opus-5-5)_
- 2026-08 · (moved 17 Dec 2026 from MEMORY.md "Gotchas": trading-template data gotchas; no youtube-studio code calls PostgREST, Alpaca or pg_net)
- 2026-08 · PostgREST silently caps at 1,000 rows. `&limit=` does not raise it. Paginate with Range headers; for RPCs, limit inside the function.
- 2026-08 · Alpaca returns about 2,000 rows a page whatever `limit` says. Always follow `next_page_token` until it is null.
- 2026-08 · Options trades API: `start=` is required, with no `end`/`feed`. The `c` field is a string, so guard it with Array.isArray.
- 2026-08 · `pg_sleep` while waiting on `pg_net` took the DB offline. Fire, then poll in a later call.
- 2026-12-12 · `pip install kokoro` fails on Python 3.13 (spacy build); use kokoro-onnx + the GitHub model files _(brand-setup, handover-and-brand-skill)_
- 2026-12-12 · Design canvases can be edited by Albert in the page: re-read canvas.json before every republish (a 409 conflict happened) _(brand-setup, claude-opus-5-5)_
- 2026-12-12 · Re-running a generator that writes a whole canvas folder overwrites hand-made files; generate per board _(brand-setup, claude-opus-5-5)_
- 2026-12-12 · A free @handle does not make a channel name unique: generic finance names had 9-18 channels with the exact display name; always search channel names, not just handles
- 2026-12-13 · Gemini (the watch route): whole long videos time out, so send 5-minute parts (--start/--end); the free allowance is 20 requests a day, shared by gemini-3.7-flash and 3.8-flash, renewed at midnight Pacific; 'high demand' 503s can hit every Flash model at once, so never plan a same-day Gemini review as a blocker; Gemini 3.6 Flash reviewing v5 found 0 of Albert's 4 notes and made 3 false slips: not a gate _(video-notes, final-qa, v6)_
- 2026-12-13 · A 3-seed voice job is ~2.5 h and hits the timeout: one seed per job; worker restarts kill long local jobs: split CPU work into slices _(buffett-v5, unknown)_
- 2026-12-13 · chunk keys must compare times in frames; 1 ms jitter made 49 of 70 paragraphs look changed _(v6, unknown)_
- 2026-12-13 · final_check chapter times must come from the render, not metadata.json _(v6, unknown)_
- 2026-12-13 · A cold-start reviewer found seam_stills failed on a fresh work folder (needed hook_durs) and the template checklist ordered voice before pictures _(benchmark-v6, unknown)_
- 2026-12-13 · Empty yt-dlp search = failed request, not zero demand; retry _(content-guide-2026-12-13, claude-opus-5-5)_
- 2026-12-13 · Crowding counts (videos over 500K) change with search wording; use 2-3 phrasings _(content-guide-2026-12-13, claude-opus-5-5)_
- 2026-12-13 · NexLev free plan: 50 MCP calls a week across ALL its tools (not per tool; plus 5 niche searches a day); it ran out on 13 Dec 2026 and returned on 17 Dec. Budget calls and plan transcript work around it; for name/clash checks scrape youtube.com search directly; vidIQ transcripts cost 5 credits each.
