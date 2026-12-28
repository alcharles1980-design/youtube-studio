Area: status
REAL findings: 0
Reviewed: fix diff 6f2f80eb..1de6c01e on ops/stall-monitor, fresh reader, round 3, 24 Dec 2026; confirmed on 4aa29396 (fixes 449121dc). 4 REAL found in round 3, all 4 closed

Everything was run in a detached scratch worktree of 1de6c01e, against the tests' fake hub and fake GitHub. No Hugging Face job, no paid call, no GitHub write.

| id | label | kind | file:line | exact command and what was seen |
|---|---|---|---|---|
| S3-1 | REAL (money), now CLOSED | guard dodged | scripts/stall.py:347 (command built), :365 (docstring claim), docs/STALLS.md paid-jobs row | A printed collect command can still launch. Eligibility is checked only when the line is printed. **Case a:** fake hub, `suite --shards 4` launched (4 jobs), shard 1 ends ERROR, the rest COMPLETED. The monitor's collect command was printed. `run_check.py` then changed in the checkout, `paidjob.py reconcile` run (the monitor's own command for unbooked jobs), printed command pasted: `launched job ...05 ... suite-1of4`, 4 jobs became 5. Reason: reconcile closes the ERROR record, so the open-run refusal no longer covers shard 1. **Case b:** the command is pasted once (collects, rc 0, 4 jobs), the checkout changes, the same line is pasted again: 4 jobs became 8, rc 0. The loop's report can be 10 minutes old and several agents read it. With an unchanged checkout: 4 stayed 4. |
| S3-2 | REAL, now CLOSED | fails open | scripts/stall.py:750-752 (`latest_lines`) | `latest` says "nothing stalled" when the check itself died. `watch_loop` on a child that is SIGKILLed: report header `(exit -9)`, empty body; `latest_lines` -> `stall watch (0 min old): nothing stalled`. The same for a child that ends in a traceback (`exit 1`, MemoryError). The reader looks only for lines starting STALLED / UNKNOWN and ignores the header. This is the one command the page tells the main chat to run at every wake-up. The loop's log does not flag it either. |
| S3-3 | REAL, now CLOSED | view hides state | scripts/stall.py:789 (`names` cut to 3), :790 | Grouping hides a job that is still billing, and marks it seen without ever naming it. `check --new-since F` with 4 finished uncollected jobs (600 min) and one RUNNING job 50 min past its own 45 min timeout plus grace. Run 1: `5 lines, 5 new: old3, old2, old1; the three oldest: old3, old2, old1`; the running job is not named and nothing says one is running. Run 2: rc 0, still not named; the keys file holds it as seen. Finished jobs that pile up are nearly always older, so the running one loses. Only `check --all` shows it. |
| S3-4 | REAL, now CLOSED | logic (NEW marking) | scripts/stall.py:717 (key), :734 (`keys |= known`) | A stall that is new is not marked NEW, in two ways, both through `main(['check','--new-since',F])`. **a)** Any one unreadable thing keeps ALL old keys: disk stalled (rc 1, NEW), then gone for two runs while only the hub was unreadable, then back: `STALLED disk`, no NEW, rc 2. With a permanent UNKNOWN (no hub client) no old stall is ever new again. **b)** The key is kind + id: pull request #7 "GitHub has not said whether it conflicts" becomes "#7 conflicts with main" -> rc 0, not NEW. The loop's log keeps only NEW lines, so both are absent from it. The page says exit 1 for stalls "not in the run before". |
| S3-5 | safe-but-noted | tests that cannot fail | tests/test_stall.py | 18 guard lines broken one at a time, 11 caught. **NOT caught (7):** (1) an unwritable keys file is reported (main, `new-since` UNKNOWN); (2) NEW marking on the early print, so every local stall could lose NEW unnoticed; (3) a source limited to the time left in the budget; (4) the refusal at zero time left; (5) `-u` in the loop's child, without which a stopped check loses its output; (6) `r['timeout'] + 0` in the record check; (7) the count line counting the whole list. |
| S3-6 | safe-but-noted | failure path | scripts/stall.py:352, :378 | A run record that parses but has an odd field (`items: 5`, `items: {}` with a key, `job_id: [..]`) raises out of `check_paid`: no paid job after it is judged. It shows as UNKNOWN paid jobs, never as fine. Records are written atomically, so this needs a hand edit. |
| S3-7 | safe-but-noted | failure path | scripts/stall.py:639-642 | The loop dies if its report or log cannot be written (seen with a folder in place of `stall_latest.tmp`: IsADirectoryError; a full disk raises the same way). The child may already have saved its keys, so that run's NEW is lost. `latest` then says no loop is running, but only after 10 minutes. |
| S3-8 | safe-but-noted | silent truncation | scripts/step_beat.py `say`, `if not n: return` | When the wrapper's stdout is non-blocking and the reader is slow, output is dropped without a word: 65,536 of 3,000,000 bytes arrived, rc 0. An ordinary pipe gave all 3,000,000. Exit code unaffected. |
| S3-9 | safe-but-noted | logic, older than this diff | scripts/step_beat.py `watch` | A command killed by a signal gives 241 (bash gives 143); a missing command gives a traceback and rc 1 (bash gives 127). Never a false 0. |
| S3-10 | safe-but-noted | failure path, older than this diff | scripts/step_beat.py `_stop` | A command that ignores TERM is left running when the wrapper gets a second TERM within 5 s of the first (seen: wrapper 143, the bash and its `sleep 25` still alive). |
| S3-11 | safe-but-noted | limits do not nest | scripts/stall.py:750, ops/stall_limits.yaml | By arithmetic, not seen: pause 300 s + a stopped check 330 s = 630 s, over the reader's fixed 10 minutes, so `latest` can say "no loop running" for up to 30 s while one runs. The inner limits do nest: 60 + 150 + 30 <= 270 < 330. |
| S3-12 | cosmetic | count | scripts/stall.py:790 | The group counts lines, not jobs: two finished, unbooked, uncollected jobs print `4 lines; the three oldest: A, A, B`. |

## Smallest patches I would accept (tried together in scratch, not applied to the branch)
Results with all four in place: the off switch refuses the launch in case a (4 jobs stay 4) and still collects a finished suite (rc 0, 4 jobs). The new probes for S3-3 and S3-4 came out right. S3-2's patch was seen only through its effect on the existing `latest` test. `tests/test_stall.py` then fails in exactly three tests: two require the old command prefix (`run_printed`), one uses a `latest` fixture with no count line. They need the new wording, plus a test for each finding. `run_printed` must pass the off switch through to the command, because the fake `run()` strips every `YS_` variable.

```diff
diff --git a/scripts/stall.py b/scripts/stall.py
index 22452396..e6901236 100644
--- a/scripts/stall.py
+++ b/scripts/stall.py
@@ -348,7 +348,7 @@ def collect_command(r, api=None, recs=()):
     sha, _, check = str((r.get('items') or [''])[0]).partition(':')
     held = lambda x: x.get('kind') == 'check' and x.get('state') == 'open' and x.get('job_id') and x.get('root') == root
     if not (held(r) and re.fullmatch(SHA, sha)): return none
-    cmd = f'cd {q(root)} && python3 pipeline/cloud_checks.py'
+    cmd = f'cd {q(root)} && YS_PAID_JOBS=off python3 pipeline/cloud_checks.py'      # the off switch: it can still adopt and collect, it cannot launch
     m = re.fullmatch(r'suite-\d+of(\d+)', check)
     if m:
         n = int(m.group(1))
@@ -387,7 +387,7 @@ def check_paid(c):
         stage = paidjob.inspect_stage(api, r['job_id'])
         if stage == 'UNKNOWN': out.append(unknown('paid-job', f'{tag}: the hub could not be asked about job {r["job_id"]}')); continue
         if stage not in paidjob.TERMINAL:
-            out.append(item('paid-job', tag, what + f': {stage}, launched {age / 60:.0f} min ago, timeout {r["timeout"] / 60:.0f} min', age, r['timeout'] + cfg['paid_grace'] * 60, unstick=abandon)); continue
+            out.append(item('paid-job', tag, what + f': {stage}, launched {age / 60:.0f} min ago, timeout {r["timeout"] / 60:.0f} min', age, r['timeout'] + cfg['paid_grace'] * 60, unstick=abandon)); out[-1]['billing'] = True; continue
         ended = None
         with contextlib.suppress(Exception): ended = api.inspect_job(job_id=r['job_id']).finished_at.timestamp()
         idle = now - ended if ended else age
@@ -699,10 +699,12 @@ def collect(c, github_only=False, fix=False, emit=None):
         c['found'] = []
         if name == ('github' if github_only else 'paid jobs') and emit: emit(list(out))
         limit = min(c['cfg']['hub_deadline_s' if name == 'paid jobs' else 'source_deadline_s'], end - time.monotonic())
+        n0 = len(out)
         try:
             if limit <= 0: raise RuntimeError('not reached: the whole check ran out of time')
             with deadline(limit): out += fn(c)
         except (Exception, SystemExit, Hung) as e: out += c['found'] + [unknown(name, f'{type(e).__name__}: {str(e)[:200]}')]      # one broken source never hides what was found
+        for i in out[n0:]: i['source'] = name
     for i in out:
         act = i.pop('_fix')
         if not (fix and act): continue
@@ -714,7 +716,7 @@ def collect(c, github_only=False, fix=False, emit=None):
     return out


-def key_of_stall(i): return f'{i["kind"]} {i["id"]}'
+def key_of_stall(i): return f'{i.get("source", "")}|{i["kind"]} {i["id"]}' + (' not-said' if 'has not said' in i['what'] else '')


 def read_keys(path):
@@ -731,7 +733,8 @@ def mark_new(items, known):
 def save_keys(path, items, known):
     """when something could not be read its old stalls are kept, so they do not come back as new"""
     keys = {key_of_stall(i) for i in items if i['stalled'] and not i['fixed']}
-    if any(i['unknown'] for i in items): keys |= known
+    unread = {i.get('source', '') for i in items if i['unknown']}
+    keys |= known if '' in unread else {k for k in known if k.partition('|')[0] in unread}      # only the sources that could not be read
     tmp = path.with_name(path.name + '.tmp'); tmp.write_text(json.dumps(sorted(keys))); os.replace(tmp, path)


@@ -742,6 +745,7 @@ def latest_lines(folder, now=None, limit=6):
     except OSError: return ['stall watch: no loop running (no report yet). Start one: python3 scripts/stall.py watch --start']
     if age > 10: return [f'stall watch: no loop running (last report {age:.0f} min old). Start one: python3 scripts/stall.py watch --start']
     bad = [clean(l)[:200] for l in text.splitlines() if l.startswith(('STALLED', 'UNKNOWN'))]
+    if not any(l.startswith('stall check:') for l in text.splitlines()): bad.append(f'UNKNOWN the last check did not finish: {clean(text.splitlines()[0] if text else "empty report")[:150]}')
     bad.sort(key=lambda l: not l.startswith('STALLED NEW'))
     more = [f'  ... {len(bad) - limit} more: cat {q(f)}'] if len(bad) > limit else []
     return [f'stall watch ({max(0, age):.0f} min old): ' + (f'{len(bad)} stalled or unreadable' if bad else 'nothing stalled')] + ['  ' + l for l in bad[:limit]] + more
@@ -766,16 +770,16 @@ def show(items, everything=False, total=None):
     """total: the whole list, for the count line; None prints no count line"""
     groups = {}
     for i in items:
-        if i['kind'] in GROUPED and i['stalled'] and not i['fixed']: groups.setdefault(i['kind'], []).append(i)
+        if i['kind'] in GROUPED and i['stalled'] and not i['fixed'] and not i.get('billing'): groups.setdefault(i['kind'], []).append(i)
     groups = {k: v for k, v in groups.items() if len(v) > 3 and not everything}
     done = set()
     for i in sorted(items, key=rank):
-        if i['kind'] in groups and i['stalled'] and not i['fixed']:
+        if i['kind'] in groups and i['stalled'] and not i['fixed'] and not i.get('billing'):
             if i['kind'] in done: continue
             done.add(i['kind'])
             rows = sorted(groups[i['kind']], key=lambda x: -(x['idle_s'] or 0)); new = [x for x in rows if x.get('new')]
-            names = lambda some: ', '.join(f'{x["id"]} ({(x["idle_s"] or 0) / 60:.0f} min)' for x in some[:3])
-            print(f'STALLED{" NEW" if new else ""} {i["kind"]}: {len(rows)} lines' + (f', {len(new)} new: {names(new)}' if new else '') + f'; the three oldest: {names(rows)}')
+            names = lambda some: ', '.join(f'{x["id"]} ({(x["idle_s"] or 0) / 60:.0f} min)' for x in some)
+            print(f'STALLED{" NEW" if new else ""} {i["kind"]}: {len(rows)} lines' + (f', {len(new)} new: {names(new)}' if new else '') + f'; the three oldest: {names(rows[:3])}')
             print(f'        unstick (the oldest): {rows[0]["unstick"]}')
             print('        all of them: python3 scripts/stall.py check --all')
             continue
```
Which part is for which: `YS_PAID_JOBS=off` = S3-1; `did not finish` = S3-2; `billing` and `names` = S3-3; `source`, `not-said` and `unread` = S3-4. The docs line on the paid-jobs row then becomes true. Other places of the same kind as S3-1: `abandon`, `reconcile` and `status` launch nothing (existing test). The "use the Hugging Face suite" line for a queued CI job launches on purpose and names itself as such.

## What I checked
- Money: a changed checkout, an ERROR shard, a second paste, `--timeout 900`, `--flavor cpu-basic`, two suites on one commit with 4 and 5 shards (9 jobs stayed 9). The existing tests cover a missing, closed or foreign-root record, an unknown kind and a wrong tests hash; breaking those guards turned them red.
- Keys file: damaged, a number, null, a list of lists, not UTF-8: read as "none known", no crash.
- Early print, exit codes and budgets: by reading, by the existing silent-service tests and by the breaks above. UNKNOWN gives exit 2 in `check`; only `latest` turned an unfinished check into "nothing stalled".
- step_beat: exit code, stdin, 3 MB of output, a closed or full output (existing test), signals.
- Test breaks: my first harness imported the unbroken `stall.py`; I threw that run away for `stall.py` and repeated it with real copies. The three step_beat breaks from the first run are valid (they run the script itself) and all three were caught. In the copies `test_context_takes_the_repo_given_or_from_git` always failed, control included, so I ignored it. `tests/test_stall.py` on the untouched commit: all good. Under 8 runs at once, `test_step_names_owners_totals_and_a_stopped_wrapper` failed in two runs whose breaks were elsewhere, so it looks sensitive to load.
- Printed commands: `latest` ran; `check` and `watch` as `--help` only; `paidjob.py status` ran; the subcommands and flags of `agents.py`, `ship.sh --resume`, `hf jobs logs|cancel`, `gh pr view`, `gh run rerun --failed` and `fuser` exist.

## What I did not check
- A real `check`, `watch --start` or the scheduled workflow; the real hub or GitHub; two loops started at once (only the lock was read); a really full disk; `--fix` in this round.
- The picture-cache, pm.py and record-page changes that came into this range by merging main.
- The earlier rounds' findings: their own reviewers confirm those.

Scratch removed: /tmp/stall3f-repo (worktree), /tmp/stall3f-probe, /tmp/stall3f.diff.

(The round 3 verdict on 1de6c01e was a fail. The final verdict is at the end.)

## Round 3 confirmation
Run on 4aa29396 (fixes 449121dc, local only) in a detached scratch worktree, fake hub and fake GitHub only, 24 Dec 2026.

| id | result | exact case and what was seen |
|---|---|---|
| S3-1 | CLOSED | The literal printed line was run by `bash -c` in 27 cases: suite with 4 shards, tests and pictures, each with: plain; checkout changed; changed after `reconcile`; one job ERROR + changed + `reconcile`; ERROR + `reconcile`; already collected; collected then changed; records deleted + changed; job gone from the hub + changed + `reconcile`. **New jobs: 0 in all 27.** It still collects (rc 0) in every unchanged case. Control: with the prefix removed, "collected then changed" launched 4, 1 and 1 new jobs, so the probe can see a launch. |
| S3-1, reach of the switch | CLOSED | `cloud_checks.py` has one `run_job` call (line 188), passed to `paidjob.start`, which calls `require_on()` (line 313) before its MONEY line and the launch. All three modes go through it. In the cases above all three printed `REFUSED: paid jobs are OFF (YS_PAID_JOBS=off)`. |
| S3-2 | CLOSED | Child killed (-9), and child ending in a traceback: `latest` says `1 stalled or unreadable` and `UNKNOWN the last check did not finish`. A finished check with nothing in it still says `nothing stalled`. |
| S3-3 | CLOSED | 4 older finished jobs and one RUNNING past its timeout, through `main --new-since`: the running job has its own line in run 1 (NEW) and in run 2. |
| S3-4 | CLOSED | Disk stall, gone for two runs while the hub was unread, back: `STALLED NEW disk`, rc 1. Same source unread: still not new (rc 0), as intended. Through the real `check_github`: pull request #7 "has not said" then "conflicts with main": NEW, rc 1; a third run: rc 0. |
| S3-5 | CLOSED | All 7 guards broken again one at a time, each turned a named test red: keys file -> `a_keys_file_that_cannot_be_written_is_said`; early NEW and count line -> `local_stalls_printed_early_are_marked_new_and_counted`; both time guards -> `a_source_gets_no_more_than_the_time_left_and_none_when_none_is_left`; `-u` -> `a_check_the_loop_has_to_stop_keeps_what_it_had_printed`; timeout -> `a_record_with_a_timeout_that_is_no_number_is_damaged_and_the_rest_is_judged`. The guards of the S3-1 to S3-4 fixes and the new heavy-lock guard also turn a test red when broken. |

`tests/test_stall.py` on the untouched commit: all good. In my copies `test_context_takes_the_repo_given_or_from_git` fails with no change too (a side effect of the copies), so it was not counted.

New in the fix diff (read once, all of it): no REAL.

| id | label | kind | file:line | what was seen |
|---|---|---|---|---|
| S3-13 | safe-but-noted | view hides state | scripts/stall.py `latest_lines` | A check that printed more than 6 stalls and then died: the count says `9 stalled or unreadable`, but the "did not finish" line falls under `... more`. Never "nothing stalled". My own patch had this; putting that line first would fix it. |
| S3-14 | safe-but-noted | failure path | scripts/stall.py `check_heavy_lock` | For a lock file that cannot be read, the hint is now `cat` and `ps` only. It no longer says how to clear the lock once nothing heavy runs. |
| S3-15 | safe-but-noted | message, older code | pipeline/cloud_checks.py through `paidjob.start` | If the checkout changed since the launch, the printed line cannot collect. It ends in `REFUSED: run ... is still open ... fetch it, or ... abandon`. Nothing is launched or lost, but abandoning would give up results already paid for. |

S3-6 to S3-12 stay as noted; I did not re-run them. Not checked: the real hub or GitHub, a real loop, GitHub's run of this commit (not pushed), and the changes that came in by merging main (including the new lines in `state.py` and `engine.py`).

Scratch removed: /tmp/stall3g-repo (worktree), /tmp/stall3g-probe.

Verdict: PASS
