# Download page per video (Cloudflare Worker + R2)

- **Id:** share-page · **Access:** API (our own Worker) · **Plan:** Cloudflare free (Workers Free, R2 free allowance) · **Owner project(s):** youtube-studio
- **Auth:** upload side: Bearer upload token; visitor side: long unguessable link AND password · **Key location:** `~/.config/cu/share.env`
  (`SHARE_PAGE_URL`, `SHARE_UPLOAD_TOKEN`, `SHARE_PAGE_PASSWORD`; never in git). The Worker holds only hashes (`PASSWORD_HASH`, `UPLOAD_TOKEN_HASH`) and `SESSION_KEY`.
- **Base URLs:** the Worker's `workers.dev` address (kept in `share.env`, not in this public repo)
- **Docs:** https://developers.cloudflare.com/r2/pricing/ · https://developers.cloudflare.com/workers/platform/limits/ · https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/
- **Status (30 Dec 2026):** built and tested locally; **NOT deployed**: `pipeline/share/DEPLOY.md`.

## What we use it for
- Albert, 30 Dec 2026 22:00 ET: "Yes, go ahead and build this": one private page per video from which someone else can download everything for upload.
- `python3 scripts/share_page.py content/<folder>` (`--check`, `--take-down`). The command refuses an incomplete package and names what is missing.
- It uploads nothing to YouTube and approves nothing: a page can exist for a video Albert has not approved, so send it only after his yes.

## Endpoints we use
| Endpoint | Purpose | Pagination | Rate limit | Notes |
|---|---|---|---|---|
| `/api/v/<page>/<file>` (GET, PUT, multipart, DELETE) | upload, verify, delete | none | 100,000 requests a day (account-wide) | 40 MB parts |
| `/api/usage` | bytes stored | R2 list cursor, read to the end | same | the script refuses above 9 GB |
| `/p/<page>` and `/p/<page>/f/<file>` | page and downloads (Range, resume) | none | login: 5 a minute per address | |
| `/health` | all bindings and secrets present | none | none | |

## Free-plan fit (Cloudflare's docs, read 30 Dec 2026)
| Limit | Free allowance | Ours |
|---|---|---|
| R2 storage | 10 GB-month | about 390 MB a video, 12 videos about 4.7 GB (a republish overwrites) |
| R2 writes / reads | 1 million / 10 million a month | tens per publish; a few per download |
| R2 egress | free | film downloads cost nothing |
| Workers requests / CPU | 100,000 a day / 10 ms | streaming does not count as CPU |
| Request body | 100 MB | 40 MB parts |
| Response body | no enforced limit | films of 150-400 MB |

Above the free storage R2 bills (USD 0.0185 a GB-month from 1 Jan 2027): take pages down once uploaded to YouTube.

## Gotchas (each one cost us time)
- Cloudflare answers 403 to Python's default User-Agent: send our own.
- The rate limit is approximate and counted per Cloudflare location (their docs): the long random password is the real protection.
- Passwords are checked as a plain SHA-256 because the free plan gives 10 ms of CPU: keep them long and random (`init` makes them).

## Health check
`curl -s -A capital-unwrapped-share/1.0 "$SHARE_PAGE_URL/health"` answers `{"ok":true}`; also the `share_page` entry of `data/feeds.yaml`.

## Take a page down
`python3 scripts/share_page.py content/<folder> --take-down` (page first, then its files).

## Evidence
- 30 Dec 2026, local only (`wrangler dev` 4.177.0, Cloudflare's runtime with a local R2, no account touched): a 95 MB test file went up in parts,
  came down whole and resumed from byte 50,000,000 with the same bytes; 416 past the end; logins refused with 429 after the limit; take-down left 404.
- Tests: `python3 tests/test_share_page.py`. **Not yet run against the real account.**

## Changelog
- 2026-12-30: added
