# Deploying the download page (run by the main chat, which holds the Cloudflare connector)

Creates: R2 bucket `cu-share` (private), Worker `cu-share` with rate limit `LOGIN_LIMITER`, secrets `PASSWORD_HASH`, `UPLOAD_TOKEN_HASH`, `SESSION_KEY`.
Once only. No spend. Card: `integrations/share-page.md`. `A` below is the account id (never written into this repo).

0. **R2 switched on?** `GET /accounts/A/r2/buckets`. Error 10042 "NotEntitled" means the account has no R2 subscription: Albert adds it in the
   dashboard (R2 > checkout; it may ask for a payment method even for the free allowance). That step is his. Stop here until it lists.
   Also check no Worker named `cu-share` exists (`GET /accounts/A/workers/scripts`): step 3 would replace it.
1. `python3 scripts/share_page.py init` in the workspace that will publish. It writes `~/.config/cu/share.env` (mode 600) and prints two hashes.
2. `POST /accounts/A/r2/buckets` with `{"name": "cu-share"}`. Do not enable public access, `r2.dev` or a custom domain on it.
3. `PUT /accounts/A/workers/scripts/cu-share`, multipart form: part `worker.js` (content of `pipeline/share/worker.js`,
   type `application/javascript+module`) and part `metadata` (`application/json`):
   ```json
   {"main_module": "worker.js", "compatibility_date": "2026-12-01", "observability": {"enabled": false},
    "bindings": [
      {"type": "r2_bucket", "name": "BUCKET", "bucket_name": "cu-share"},
      {"type": "ratelimit", "name": "LOGIN_LIMITER", "namespace_id": "3001", "simple": {"limit": 5, "period": 60}},
      {"type": "secret_text", "name": "PASSWORD_HASH", "text": "<from step 1>"},
      {"type": "secret_text", "name": "UPLOAD_TOKEN_HASH", "text": "<from step 1>"},
      {"type": "secret_text", "name": "SESSION_KEY", "text": "<random>"}]}
   ```
   Make `SESSION_KEY` inside the connector's code (32 bytes from `crypto.getRandomValues`, as hex) and do not return or print it.
   A later code-only upload adds `"keep_bindings": ["secret_text"]` and leaves the three secret entries out.
4. `POST /accounts/A/workers/scripts/cu-share/subdomain` with `{"enabled": true, "previews_enabled": false}`; `GET /accounts/A/workers/subdomain` gives `S`.
5. In `~/.config/cu/share.env` set `SHARE_PAGE_URL=https://cu-share.S.workers.dev` (not in git).
6. Check: `curl -s -A capital-unwrapped-share/1.0 "$SHARE_PAGE_URL/health"` answers `{"ok":true}` (503 = a binding or secret is missing);
   `/` answers 404.
7. First real page (verifier), in a workspace with the Hugging Face token and about 400 MB free:
   `python3 scripts/share_page.py content/2026-12-17-spacex-filings-story`. Then, from the link and password in the handout file:
   log in, download the film, compare its sha256 with `media.json`, resume once (`curl -C -`), and see a wrong password refused and the
   sixth try in a minute answer 429. Paste the evidence (no link, no password) into the card.

With Wrangler instead of the connector (needs Albert's `wrangler login` or an API token), steps 2 to 4:
`cd pipeline/share && npx wrangler r2 bucket create cu-share && npx wrangler deploy`, then `npx wrangler secret put <NAME>` for the three.

## Lost workspace or changed password
The values exist only in `share.env`; there is no restore path and none is needed: run `init` again and set the two new hashes on the Worker.
The token also makes each page's address, so pages made before must be removed by hand: delete the objects of bucket `cu-share` (dashboard or connector).
To change only the password, edit `SHARE_PAGE_PASSWORD` (use a long random one), run `init` for its hash, set `PASSWORD_HASH`, and republish
each live page so its handout is rewritten; old sessions end at once.

## Remove the whole thing
Delete the Worker `cu-share`, then the objects and the bucket.
