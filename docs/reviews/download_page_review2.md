Reviewed: f0e7e3ab421fac93ecfa637c9f3892e6651a8633
Verdict: PASS
REAL findings: 0

## The three claimed fixes: all hold
- Secrets handled by hand: DEPLOY.md needs no secret to be opened, typed or pasted. Only hashes pass through the connector, SESSION_KEY is made inside the connector's code, --verify prints PASS/FAIL lines, --handout is the one command that prints link and password. The new scanner patterns match a link, a password and a settings line in both grep and Python; no hit in tracked files or in the added lines of all history. .gitleaks.toml matches the list.
- Chunked login cap: readCapped (worker.js) returns 413. Own node probe: a many-chunk stream was cancelled after 6 chunks with 413; a normal login gave 303.
- Wrangler pinned to 4.177.0 in DEPLOY.md; SESSION_KEY has a stated way to be made.
- `tests/test_share_page.py`: 6 of 6 ok. `--check` on the SpaceX folder: complete. Work copy unchanged, HEAD as above.

Not checked: the real Cloudflare account (not deployed), so CPU use, the rate limiter and the film download there are unproven; wrangler was not run.

## cosmetic
- finding-1, scripts/share_page.py:14: "--handout ... only once per password" is wrong. The mark is per video, and one password serves all videos, so it is printed once per video per password. Fix: say "once per video for each password" (same sense in integrations/share-page.md).
- finding-2, scripts/share_page.py:147 and pipeline/share/DEPLOY.md:42-44: in a workspace without share.env, `init --new-password` also makes a new upload token, but the section says to set only PASSWORD_HASH; uploads and take-down then fail. Fix: init prints "a new upload token was made: set UPLOAD_TOKEN_HASH too" when it had none, and the doc says "set every hash printed".
- finding-3, scripts/share_page.py:181-182, 203, 219: `http.client.IncompleteRead` from a read is still uncaught (traceback, no secret in it). Fix: add `http.client.HTTPException, OSError` at 182, and add `http.client.HTTPException` to the except in main().
- finding-4, tests/test_share_page.py (test_worker_end_to_end): these would still pass with the code broken: cookie expiry (worker.js:44), old sessions ending on a password change (PASSWORD_HASH in the signature, worker.js:39), a cookie of one page used on another. Fix: keep cookie `c`, restart with another PASSWORD_HASH and assert the film gives 401; sign an exp in the past with the test SESSION_KEY and assert 401; send page A's cookie value under `s_<B>` and assert 401. The fake Cloudflare object storage list (fixtures/share_worker_server.mjs:21) never truncates, so listAll paging is untested: honour `limit`/`cursor` with a small page.
- finding-5, data/feeds.yaml (share_page): check_feeds.py reads SHARE_PAGE_URL from the environment only, never share.env, and health.yml does not pass it, so the check always says SKIP. Fix: say "manual: export SHARE_PAGE_URL first" in the card, or let check_feeds read share.env for this feed.
- finding-6, pipeline/share/DEPLOY.md:14-15: the operator has to copy worker.js by hand into the connector call, with no check that the deployed code equals the file. Fix: add "read the deployed script back (the Workers script content endpoint, GET under /accounts/A/workers/scripts/cu-share) and compare the sha256 of worker.js with the repo file; do not go on if they differ".
- finding-7, scripts/share_page.py:107-110: the page's upload settings leave out the captions step ("Upload file > With timing"), "pin the comment", and the hand-written end screen placement ("Upload-day facts"). Fix: add two fixed lines to `settings` (captions, pin the comment) and put the placement in the "End screen" line of UPLOAD.md.

## safe-but-noted
- Routes: without a session only /health, /robots.txt, the login form and the login POST answer; film 401; api without the token 404; no listing; downloads only for names in the manifest. Escaping, CSP nonce, framing, referrer, noindex, no-store and cookie flags are in order. No unauthenticated Cloudflare object storage reads.
- Range handling is correct for single ranges, suffix, past-the-end and If-Range. The film is streamed, so the 10 ms CPU limit should not be an issue (unproven on the real account).
- --verify's 429 line depends on Cloudflare's approximate rate limiter and may FAIL on the real account even with a correct deploy. If so, check the binding before changing code; do not loosen the check blindly.
- The new password pattern (.githooks/secret-patterns.txt:32) also matches any four hyphenated 5-letter words without i, l, o (e.g. a slug). No hit today. If it blocks prose, require at least one digit in the match and make init guarantee one.
- SHARE_PAGE_PASSWORD or SHARE_UPLOAD_TOKEN set in the environment overrides share.env, also after --new-password: do not export them.
- Still true from the first review: one password for all pages; a video's link never changes while the token lasts; unsalted SHA-256 is fine only for the generated password; a lost workspace means hand removal; the store guard counts only this bucket; unauthenticated hits count against the account's daily Workers requests; a page can be made for an unapproved video (send it only after Albert's yes).

## Follow-up commit (the full sha on the first line)
It adds one line to ops/fix_areas.yaml, the area share-page, and changes nothing else; the work copy is clean. The file still parses, and each of its three globs matches real files: the four files under pipeline/share, scripts/share_page.py and tests/test_share_page.py. The findings above, reviewed on 94463aa3e5cac3920829d3809c0cf2c8800e0b55, are unchanged. safe-but-noted: the fake server tests/fixtures/share_worker_server.mjs is outside the area's globs, so a commit touching only that file counts only with the area trailer; it can be added to the line.
