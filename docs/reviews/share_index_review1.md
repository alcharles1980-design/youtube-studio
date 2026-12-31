Reviewed: 75bf7a3b370672e9afac1a77e7f6bce3e15c6d83
Verdict: PASS
REAL findings: 0
Area: share-page

Run: tests/test_share_page.py once, niced: all 9 pass, Worker half included (test_index among them). Secret scan of `git log -p 877f5b56..HEAD`: nothing (the only long hex hit is the review hash in ops/fix_rounds.csv). Work copy unchanged. Nothing was run against the real account. Test-gap notes below come from reading the code; no mutation was run.

## Checked, no flaw
- No way to the index or its list without the password: GET shows only the login form unless the set cookie verifies (worker.js:300-302); `/i/<id>/f/...` is 404; index.json and tries.json are in no manifest, so they are never served as files; a made-up address or a page id used as an index is refused without a try being counted.
- Index id: HMAC of the upload token over "index", 128 bits, same strength as a page id; it cannot clash with "page:<folder>" and neither gives the other. No page links to the index.
- Sessions: the set cookie is signed for "set", a page cookie for its page id, so neither can be renamed into the other. `__Host-`, Path=/, HttpOnly, Secure, SameSite=Lax, 12 h, expiry is inside the signature. A new password ends all sessions. There is no logout (there was none before). A page session does not reach the index or another page.
- Removal: the list is read from the bucket on each view; take-down deletes the manifest first, so the folder leaves the list and `/p/<id>` is 404 at once.
- Escaping of title, date and every missing text goes through esc(). The index uses the same headers as a page (private, no-store; noindex; CSP).
- Publish and index: the list needs no rebuild, so a failure between publish or remove and register_index leaves no stale entry. Only the very first run could leave a live page with no index yet; the next run or `--index` fixes it. The link is stable across rebuilds. No new output prints a secret; only the two handout commands print link and password, the index once per password.
- ops/kept_branches.txt: three added lines, nothing changed or removed.

## finding-1: safe-but-noted. Whoever holds the index link can keep the owner out of the index
pipeline/share/worker.js:290 (takeTry). Plainly: 10 posts to the index login every 15 minutes, with any password, keep the index login shut for as long as they go on; the right password is refused too. It clears at most 15 minutes after they stop. It does not lock the page links, and a session already open keeps working for up to its 12 hours. If the owner holds only the index link, that is everything, for as long as the attack lasts. No access is gained, and only someone who was given or leaked the link can do it. (An index-password holder sees every page link, but already has all the videos.) No change needed; say it to the owner in one line.

## finding-2: safe-but-noted. An old index link stays alive after the upload token changes
scripts/share_page.py:199 and worker.js:280. The token changes when ~/.config/cu/share.env is lost (a new workspace) and `init` runs again. The old v/<old id>/index.json stays in the bucket, so the old link still lists every page, new ones included (the current password is still required). Old pages are also listed beside their re-published copies, and `--take-down` cannot reach them. The "one link" the owner was given also changes then.
Fix: in register_index write `{"token": "<sha256 of the upload token>"}`; in the Worker, for kind 'i', read index.json and treat it as absent unless that value equals env.UPLOAD_TOKEN_HASH (login and GET). Keep share.env somewhere that survives the workspace; clearing old duplicate pages still has to be done by the main chat.

## finding-3: cosmetic. A live change can be reported as a failure
scripts/share_page.py:465 and :468. If register_index fails after a take-down or a publish, the command exits 1 and never says "taken down" or "page ready", although the change is live and the list already shows it.
Fix: wrap the two calls; on ShareError print "done; the index address was not registered (run share_page.py --index)" and go on.

## finding-4: cosmetic. --verify blames --index when the index is only locked
scripts/share_page.py:332-339. Each verify and handout uses an index try; with a 429 the line says "if not: share_page.py --index".
Fix: keep the status from `login(index, password)` and, on 429, say "the index is locked by too many tries: wait 15 minutes".

## finding-5: cosmetic. Three test gaps (code is correct today)
tests/test_share_page.py test_index:
- No missing text holds markup, so dropping esc() on the index's missing list (worker.js:122) would still pass. Fix: publish a manifest with `missing: ['<img src=x>']` through `owner.put_bytes` plus one file entry, and assert `<img` is not in the index body.
- The fixture's list() ignores `include` and never truncates, so dropping `['customMetadata']` still passes (harmless: the manifest fallback covers it) and paging is not proven for the index. Fix: return customMetadata only when asked and page at a small size set by an env variable.
- No GET of `/i/<unregistered id>` with a valid set cookie. Fix: assert it is 404.

## finding-6: safe-but-noted. Very old manifests
A page published before the manifest carried "missing" would be listed as "Complete" (worker.js:122). Fix: after deploy, re-publish each live page once, then look at the index.

Also for the card (integrations/share-page.md:31): "whoever gets this link gets all videos" should read "this link and the password".
