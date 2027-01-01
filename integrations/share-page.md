# Download page per video (Cloudflare Worker + R2)

- **Id:** share-page · **Access:** API (our own Worker) · **Plan:** Cloudflare free (Workers Free, R2 free allowance) · **Owner project(s):** youtube-studio
- **Auth:** upload side: Bearer upload token; visitor side: long unguessable link AND password · **Key location:** `~/.config/cu/share.env`
  (`SHARE_PAGE_URL`, `SHARE_UPLOAD_TOKEN`, `SHARE_PAGE_PASSWORD`; never in git). The Worker holds only hashes (`PASSWORD_HASH`, `UPLOAD_TOKEN_HASH`) and `SESSION_KEY`.
- **Base URLs:** the Worker's `workers.dev` address (kept in `share.env`, not in this public repo)
- **Docs:** https://developers.cloudflare.com/r2/pricing/ · https://developers.cloudflare.com/workers/platform/limits/ · https://developers.cloudflare.com/workers/runtime-apis/bindings/rate-limit/
- **Status (31 Dec 2026):** deployed (Worker `cu-share`, bucket `cu-share`); how: `pipeline/share/DEPLOY.md`.

## What we use it for
- Albert, 30 Dec 2026 22:00 ET: "Yes, go ahead and build this": one private page per video from which someone else can download everything for upload.
- `python3 scripts/share_page.py content/<folder>` (`--check`, `--verify`, `--handout`, `--take-down`; `--allow-incomplete`, `--film-key`). The command refuses an incomplete package and names what is missing.
- It uploads nothing to YouTube and approves nothing: a page can exist for a video Albert has not approved, so send it only after his yes.

## Secrets: how they move
- `share_page.py init` makes them; they sit only in `share.env` (mode 600, outside the repo). Nobody opens that file.
- `--handout` prints the link and password **once**, for the main chat to relay. Nothing else prints them.
- **Change the password after sharing** (once the person has their files): `python3 scripts/share_page.py init --new-password`
  (then set the printed hash on the Worker; `pipeline/share/DEPLOY.md`). It passed through a chat, so treat it as used.
- The secret scanner (`.githooks/secret-patterns.txt`) refuses a commit holding a page link, the password or its settings line.

## What a page holds (the pack)
Film; thumbnails A and B (and any `endscreen*`/`banner*` image in the video folder); captions; `upload-pack.txt` (titles, description,
tags, hashtags, chapters, pinned comment, every upload setting); `pack.zip` (all of that but the film). An incomplete package is refused;
`--allow-incomplete` publishes what exists with the missing list on top. Nothing is made up: template placeholders count as missing.

## The one link: every video as a folder
`/i/<index>` lists every published video (title, date prepared, complete or what is missing) and opens each one with that single login.
The Worker reads the list from the bucket each time, so publishing or taking down a video updates it; the link stays the same while
the upload token does. `--index` makes it on its own (publishing and taking down do it too). `--handout-index` prints link and password,
once per password. Its session (cookie `__Host-set`, 12 h) opens every page: whoever gets this link gets all videos. A page's own
link and login still open that page only. It takes 10 password tries per 15 minutes, like a page.

## Endpoints we use
| Endpoint | Purpose | Pagination | Rate limit | Notes |
|---|---|---|---|---|
| `/api/v/<page>/<file>` (GET, PUT, multipart, DELETE) | upload, verify, delete | none | 100,000 requests a day (account-wide) | 40 MB parts |
| `/api/usage` | bytes stored | R2 list cursor, read to the end | same | the script refuses above 9 GB |
| `/p/<page>` and `/p/<page>/f/<file>` | page and downloads (Range, resume) | none | login: 10 tries a page per 15 minutes | counted in `v/<page>/tries.json` |
| `/i/<index>` | the list of all pages | R2 list read to the end | same 10 tries per 15 minutes | pages published before it are listed too |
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
- Cloudflare's rate limit binding is approximate: per location, counts updated in the background (their docs). On the real account, 30 Dec 2026, it
  let 15 quick tries through. It is only a first filter. The guarantee is ours: each page takes 10 password tries (right or wrong) per 15 minutes,
  counted in the bucket before the password is looked at; then 429, also for the right password. Open sessions go on. It clears by itself.
  Someone holding a link can lock that page's login for 15 minutes, again and again; they cannot get in, and open sessions go on.
  The cure then is `--take-down` and a new upload token (a new address).
  `--verify` uses 2 of the real page's 10 tries and `--handout` 1. It passes the lock-out line only when the page's own count locked a
  throwaway page (where Cloudflare's limit answers first it waits a minute and goes on).
- Passwords are checked as a plain SHA-256 because the free plan gives 10 ms of CPU: keep them long and random (`init` makes them).

## Health check
`curl -s -A capital-unwrapped-share/1.0 "$SHARE_PAGE_URL/health"` answers `{"ok":true}`; also the `share_page` entry of `data/feeds.yaml`.
Film store still private (needs no key; 401 is right, 200 means check the dataset's settings at once):
`curl -s -o /dev/null -w '%{http_code}\n' https://huggingface.co/api/datasets/Greattests/youtube-studio-media`
(30 Dec 2026: 401). `--verify` checks the same.

## Take a page down
`python3 scripts/share_page.py content/<folder> --take-down` (page first, then its files).

## Evidence
- 30 Dec 2026, local only (`wrangler dev` 4.177.0, Cloudflare's runtime with a local R2, no account touched): a 95 MB test file went up in parts,
  came down whole and resumed from byte 50,000,000 with the same bytes; 416 past the end; logins refused with 429 after the limit; take-down left 404.
- Tests: `python3 tests/test_share_page.py`. Real account: see the lines above.

## Changelog
- 2026-12-30: added
