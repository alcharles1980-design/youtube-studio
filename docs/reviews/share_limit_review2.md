Reviewed: 877f5b56cb6b6c2820b01a547613fc30f6aa9e31
Verdict: PASS
REAL findings: 0

Area: share-page

Run: tests/test_share_page.py once (all pass, Worker half included); mutation harness in /tmp/ship/sl_rev2; --check and pack text of the three video folders; secret scan of `git log -p 4d93d3c8..HEAD` (nothing found). The work copy is unchanged. Nothing was run against the real account.

## The three earlier findings: all fixed
- --verify (scripts/share_page.py, login and lockout): a 429 counts only when its body holds the page's own "Wait 15 minutes"; Cloudflare's 429 is waited out and gives 0 if it never clears. The test with MAX_TRIES raised and the limiter on expects FAIL.
- Race test: proven. 30 wrong tries together give 1x401 and 29x429 on the real code, and 30x401 with `{ onlyIf }` removed, so the assert now fails. A fail-open `catch` lets the right password in (303) with the store down, which the FAIL_TRIES assert catches.
- Extra image names: plain names only, at most 60 characters (73 with the hash prefix, under the Worker's 81), one file per name, others listed as missing. The live manifest is no longer removed before a refresh, so a failed publish leaves the page as it was.

## finding-1: safe-but-noted. The first-ever try of a page has no race test
tests/test_share_page.py:289-300. The code is correct, but with `: undefined` in place of the `if-none-match: *` headers in worker.js takeTry, 30 tries on a page with no tries.json all get 401 (run), while the shipped test still passes because tries.json exists before its pool.
Fix: after the existing pool assert, `owner.remove(page, 'tries.json')`, run the same pool again and repeat the same assert.

## finding-2: safe-but-noted. Someone holding the link can keep the owner locked out
pipeline/share/worker.js takeTry. 10 requests in each 15 minutes keep that page's login shut for as long as they go on (the window is fixed, not extended by refused tries). No access is gained, open sessions go on, and the card says so. No change needed.

## finding-3: cosmetic. The card names a cure that has no command
integrations/share-page.md:53. "a new upload token (a new address)": `init` and `init --new-password` both keep the token.
Fix: write how (take every page down first; the main chat then removes and remakes share.env with `init` and sets both new hashes), or say there is no command for it yet.

## finding-4: cosmetic. --verify can pass the private-store line with no store name
scripts/share_page.py:416 and :315. Only for `--verify --allow-incomplete` with no film and no media.json "repo_id": the address ends in /None, Hugging Face answers 401 and the line says PASS.
Fix: `private = hf_private(store_repo) if store_repo else None`.

## finding-5: cosmetic. The endpoint table lacks the new listing call
integrations/share-page.md, endpoint table: add GET to `/api/v/<page>` (stored names; upload token only).

## Full hunt, no flaw found
- Lock: counter in v/<page>/tries.json, never served (not in the manifest), deleted on take-down, kept by clear_old. A made-up page is neither counted nor checked. Lost writes and store errors refuse. Added CPU is a small JSON parse.
- Routes: no new public route. Downloads serve only manifest names; content types come from a fixed table; downloads are attachments with cleaned names. The listing call is behind the upload token and limited to one page id.
- Escaping: the missing box and labels go through esc().
- Publishing: manifest last; zip and text built from the video folder with flat names; linked files refused; --allow-incomplete is off unless given and adds no source of files; the film must be an mp4 matching its sha256. (UPLOAD.md, metadata.json and media.json themselves would be read through a link; only named fields leave them, and it needs write access to the repo.)
- Secrets: none in the added lines or branch history; link and password are printed by --handout only.
