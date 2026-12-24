Area: picture-cache
REAL findings: 0

Round 5, fix diff only: `git diff 0a36c72f..14664eb8` (fix commit c03f0935, local HEAD 14664eb8). Nothing in the repo was edited. No real Hub, no token read, no paid job.
Probes used local servers and copies under /tmp/pc5-* (now removed). The production path means a fresh interpreter started by `subprocess.Popen` with the real huggingface_hub 2.7.0 client.

## Findings
| ID | Label | Finding | Evidence | Fix |
|---|---|---|---|---|
| X1 | safe-but-noted | No test covers a SUCCESSFUL download or upload on the production path (media_cache.py:246-251, 438-442). The silent-server tests do run that path, but only its start, a successful lookup, the stalls, the kill and the alarm. Every successful transfer in the suite goes through the fork branch and FakeHub. The mirror could stop working with the suite green. Not REAL, because the path is partly tested and it works today: my working local Hub sent and fetched 3,000 entries through it. | Two breaks of `__main__` in a scratch copy: real downloads land in the wrong folder; the success message of downloads and uploads is never delivered. Both: `SURVIVES`. Unbroken code, own probe: `cold (0, 3000) 19.1 s`, `fresh machine, full hub: 3000 hit (3000 from Hugging Face), 0 built` | Let the test server also answer commit and `/resolve/`, then do one round trip with `mc.Hub()`. This is the most useful missing test. |
| X2 | safe-but-noted | Four more breaks survive the tests: (a) the reader waits for end-of-file instead of `ok` (line 274); (b) the killed process is not reaped (line 251); (c) the report shares the child's stdout, so a stray print could be read as a result (line 249); (d) the `left <= 0` return is removed (line 269; by reading, the loop still ends it at once). The code itself is right on a, b and c (see 1 and 2 below). | `wait_eof SURVIVES`, `noreap_prod SURVIVES`, `prod_shares_stdout SURVIVES`, `budget_no_early_return SURVIVES` | One test with a stand-in Hub script: grandchild holds the pipe, a stray print, no child left afterwards. |
| X3 | safe-but-noted | The Hub process inherits the build's stdout and stderr (line 249). If the build is killed by KILL or TERM during a silent call, a caller that captures its output waits for end-of-file until the orphan's alarm: at most limit + 31 s, so up to 631 s in a pull. The callers found (render_video.py:95,97, preview.py:73, spec_join.py:227) set no timeout. | `test_a_hub_process_whose_build_was_killed_ends_by_itself` depends on this inherited pipe; callers by grep | Pass `stdout=subprocess.DEVNULL`. That test must then watch the process another way. |
| X4 | safe-but-noted | A build killed by KILL or TERM leaves one `.tmp-` folder, until `_sweep` removes it after a day. It is never read. The doc's "killed and reaped" holds for a call that ends and for Ctrl-C, not for a killed build. | `B KILL 1.3 ... tmp left 1 entries 0 ... next ((60, 0), True)`; same for TERM; `B INT ... orphans 0 ... tmp left 0` | None needed. |
| X5 | cosmetic | A line that is not a JSON object raises out of `_job` (line 287 or 274). The build is right and says so, but the "skipped N of M entries" line is missing and entries that had arrived are dropped. I found no way for the real child to write such a line. | stand-in `garbage`: `could not read the Hugging Face mirror (UnicodeDecodeError ...)`, 1 built, right | Turn it into a HubError inside `_job`. |

## The seven questions
1. **Control always comes back.** 13 hostile stand-in children, each run in the lookup and the pull through the production Popen branch, limits 3-4 s: ignores TERM and INT; grandchild holds the pipe (with and without `ok`); endless stream without a newline; endless valid lines; half a message; `ok` without a newline; exit before writing; garbage; a non-object; bad indexes; a stray print; an 8 MB message. Every one returned within 4.1 s, built the file, and left no child, zombie, extra descriptor or temp folder. Peak memory was 219 MB. With `ok` sent and a grandchild holding the pipe, the parent returned in 0.1 s. Parent killed by KILL or TERM at 1.3, 1.6 and 2.0 s of a live pull: the orphan was gone within 0.73 s (it probably fails on its broken pipe). Against a silent Hub its alarm ends it. By reading, it only ever writes into its own `.tmp-` folder.
2. **Pipe protocol holds.** A path containing a newline plus `{"ok": true}`, a non-UTF-8 byte and a 300,000-character name came back identical (`odd names round trip True`). Results use their own descriptor, so a child's print to stdout is not taken for a result.
3. **Production path: partly tested (X1).** The fork branch cannot run in production: it needs an `api` or `download` argument, and the only production constructor is `Hub()` in `mirror_for`.
4. **Cost is fine.** Lookup is one call per 500 pictures, a pull is one call for the whole stage, an upload is one call per 100 entries. A call to the local server takes 0.3-0.6 s including the interpreter start. One stage of 3,000 tiny pictures:

| Case | Hub processes | Total | Time in Hub calls |
|---|---|---|---|
| warm local cache | 6 | 3.7 s | 3.1 s |
| cold, empty Hub | 36 | 19.1 s | 17.2 s |
| new machine, full Hub | 7 | 46.6 s | 44.5 s (12,000 requests) |

   With both stages, a warm build adds about 6 s of Hub calls. These figures leave out real network time and the hashing of real, larger pictures.
5. **Budget and "nothing more is asked" hold on lookup, pull and push.** With the budget used up just before each of the three calls, the files were right, the reason was said once, and the second stage printed one "skipped the mirror" line. Messages are per stage, not per picture. Removing the budget turns a test red.
6. **Partial files are never read.** Pull cut at 0.2-1.2 s on the production path: 0, 4, 8, 13 or 23 entries kept, all files right, `tmp left 0`. Entries are judged only after the child is dead, then renamed into place whole.
7. **Breaks that turn a test red:** no kill at the limit (production and fork), no budget, no alarm. **Breaks that survive:** the two in X1 and the four in X2.

Test file on a clean export of HEAD, through the queue: `made pictures: media cache test: all good`.

## NOT CHECKED
A real Hub; hf_xet transfers (every probe had xet off, though hf_xet is the default here); rate limiting; the full-length limits as timings; real-size pictures at 3,000; a child stuck in an uninterruptible disk wait; whether earlier findings are fixed (the other reviewer has that).

Verdict: PASS
