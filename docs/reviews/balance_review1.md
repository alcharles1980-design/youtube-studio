Area: money and launch pages
REAL findings: 2
Reviewed: 3b3d984dfac1d3f00d8f0507cf1a72173df53ad6 (change = ops/listen-cloud-dec29..3b3d984d)

| id | label | finding | proof |
|---|---|---|---|
| H1 | REAL | A low balance blocks the adoption of a film job that is already out and being paid for, and the message then says "abandon it or fix the cause": abandoning cancels a running, paid film. | Two-job film on the fake hub, job 1's id removed and its launching mark set while the hub listed it: balance 0.0 gave rc 2, job 1 still without an id. |
| H2 | REAL | The token follows a redirect to another host: urllib copies the Authorization header onto the redirected request. | Local server A answered 302 to server B; B received the full Bearer header with a dummy token. |
| H3 | safe-but-noted | The cloud tail uploads its inputs before the look, then says "Nothing was uploaded or launched". | Tail fixture with balance 0.0: 6 files uploaded, 0 launched, 0 rows. |
| H4 | safe-but-noted | The rule "less than the estimate is refused" and the $10 line had no test that fails without them. | Two mutations survived. |
| H5 | safe-but-noted | The 15 s timeout is per network read, not for the whole look, inside the paid-job lock. | One byte every 2 s kept it busy for 40 s. |
| H6 | safe-but-noted | Each launch is compared only with its own expected cost; jobs already out are not added. | Read credit_left and all callers. |
| H7 | safe-but-noted | The generated session state files are not current at this commit. | state.py check in a clone. |
| H8 | cosmetic | Message details at an estimate of 0 and beside $10.49. | Called with 0 and 0, and 10.49 and 0.50. |
| H9 | cosmetic | P102 still carries the old plan; RIGHTS row 11 still asks what row 17 answers. | Read both. |
| H10 | cosmetic | A misspelt address, and Oracle called strongest in demand, in the next-video report. | Compared the file's own tables. |
| H11 | safe-but-noted | The voice page's take choice cannot be re-made from the saved data. | Compared with build.py and measures.json. |
| H12 | safe-but-noted | The voice question does not mention two cautions of the research file. | Compared the three pages. |

(Shortened by the main chat from the reviewer's report of 29 Dec 2026, 13:35 ET.)

Verdict: FIX FIRST
