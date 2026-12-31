# Deploying the download page (run by the main chat, which holds the Cloudflare connector)

Creates: R2 bucket `cu-share` (private), Worker `cu-share` with rate limit `LOGIN_LIMITER`, secrets `PASSWORD_HASH`, `UPLOAD_TOKEN_HASH`, `SESSION_KEY`.
Once only. No spend. Card: `integrations/share-page.md`. `A` below is the account id (never written into this repo).

**No secret value is ever read, typed or pasted.** Never open, `cat` or edit `~/.config/cu/share.env`: only `share_page.py` touches it.
What passes through the connector are SHA-256 hashes of long random values, which cannot be used to log in.

0. **R2 switched on?** `GET /accounts/A/r2/buckets`. Error 10042 "NotEntitled" means the account has no R2 subscription: Albert adds it in the
   dashboard (R2 > checkout; it may ask for a payment method even for the free allowance). That step is his. Stop here until it lists.
   Also check no Worker named `cu-share` exists (`GET /accounts/A/workers/scripts`): step 2 would replace it.
1. `POST /accounts/A/r2/buckets` with `{"name": "cu-share"}`. Then confirm it is closed (also if it already existed):
   `GET /accounts/A/r2/buckets/cu-share/domains/managed` says `enabled: false` and `.../domains/custom` lists none. Never enable either.
2. `PUT /accounts/A/workers/scripts/cu-share`, multipart form: part `worker.js` (content of `pipeline/share/worker.js`,
   type `application/javascript+module`) and part `metadata` (`application/json`):
   ```json
   {"main_module": "worker.js", "compatibility_date": "2026-12-01", "observability": {"enabled": false},
    "bindings": [
      {"type": "r2_bucket", "name": "BUCKET", "bucket_name": "cu-share"},
      {"type": "ratelimit", "name": "LOGIN_LIMITER", "namespace_id": "3001", "simple": {"limit": 5, "period": 60}},
      {"type": "secret_text", "name": "SESSION_KEY", "text": "<random>"}]}
   ```
   Make `SESSION_KEY` inside the connector's code (32 bytes from `crypto.getRandomValues`, as hex) and do not return or print it.
   A later code-only upload sends the same `metadata` with `"keep_bindings": ["secret_text"]` added and the `secret_text` entry left out
   (the `r2_bucket` and `ratelimit` entries stay in `bindings`).
3. `POST /accounts/A/workers/scripts/cu-share/subdomain` with `{"enabled": true, "previews_enabled": false}`; `GET /accounts/A/workers/subdomain` gives `S`.
4. In the workspace that will publish: `SHARE_PAGE_URL=https://cu-share.S.workers.dev python3 scripts/share_page.py init`.
   It makes the upload token and password, saves them (mode 600) and prints `PASSWORD_HASH` and `UPLOAD_TOKEN_HASH`.
   Set both: `PUT /accounts/A/workers/scripts/cu-share/secrets` with `{"name": "<name>", "text": "<hash>", "type": "secret_text"}`.
   (Where `CLOUDFLARE_API_TOKEN` and `CLOUDFLARE_ACCOUNT_ID` are set, `init` sets all three secrets itself and prints no hash.)
5. Check: `curl -s -A capital-unwrapped-share/1.0 https://cu-share.S.workers.dev/health` answers `{"ok":true}` (503 = a binding or secret is missing).
6. First real page, in a workspace with the Hugging Face token and about 400 MB free:
   `python3 scripts/share_page.py content/2026-12-17-spacex-filings-story`, then the same with `--verify`. It logs in itself, downloads and
   resumes the film, locks a throwaway page with wrong passwords (this can take a few minutes where Cloudflare's limit answers first) and checks that the Hugging Face film store is private; it prints PASS/FAIL lines only.
   Paste those lines into the card.
7. Only for a video Albert approved, and a minute after `--verify` (Cloudflare's login limit): the same command with `--handout`, run by the main chat,
   prints the link and password once. Relay it to him; write it in no file.

With Wrangler instead of the connector (needs Albert's `wrangler login` or an API token), steps 1 to 4, from `pipeline/share/`:
`npx wrangler@4.177.0 r2 bucket create cu-share`, `npx wrangler@4.177.0 deploy`,
`openssl rand -hex 32 | npx wrangler@4.177.0 secret put SESSION_KEY`, then `secret put` for the two hashes `init` prints.

## The one link for all videos
After uploading a `worker.js` that has it: `python3 scripts/share_page.py --index`, then `--verify` on a video, then, run by the main chat,
`python3 scripts/share_page.py --handout-index` (prints the link and password once). Publishing and taking down keep the list right.

## Change the password (after sharing; or to cut someone off)
`python3 scripts/share_page.py init --new-password`, then set the printed `PASSWORD_HASH` as in step 4 (with a Cloudflare token in the
environment the one command does both). Old sessions end at once. It is one password for every page; `--handout` can then be run again.

## Lost workspace
The values exist only in `share.env`; none needs restoring: run `init` again (step 4) and set the new hashes.
The token also makes each page's address, so pages made before must be removed by hand: delete the objects of bucket `cu-share` (dashboard or connector).

## Remove the whole thing
Delete the Worker `cu-share`, then the objects and the bucket.
