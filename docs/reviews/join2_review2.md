Area: ship-checks
REAL findings: 1
Reviewed: 4e748119be4ab9342d24bfc65a142776e7bef8e5 (change = origin/main...4e748119)

| id | label | finding | proof |
|---|---|---|---|
| D1 | REAL | The clean-tree test no longer reliably catches a command that writes a tracked file only when it runs after another one. Before, all 22 commands ran in one copy in a fixed order. Now each runs in whichever copy is free, so what an earlier command left behind (a git-ignored file, a file inside .git) may or may not be there, and the answer changes from run to run. Only ship.sh followed by check_repo.py keeps its order. No command does this today: the only things left behind are `__pycache__` and the session ledger. So this is a weaker check, not a live fault. Fix, keeping the speed: after each job, also fail if the command left a new ignored file or a new file in .git, apart from a short named list (`__pycache__`, sessions/ledger, git's own index and logs). Then no command can depend on an earlier one unseen and the order stops mattering. Or keep the old order in one copy. | Both versions of the test on a small repo with stand-in scripts, each pair run twice. rules.py after state.py by an ignored file: old caught 2 of 2, new missed 2 of 2. check_repo.py after approve.py, and media_prune.py after rules.py: old caught 4 of 4 each, new missed 4 of 4 each. rules.py after session.sh, and adapter.py after session.sh, by an ignored file: new caught one run and missed the other. |
| D2 | safe-but-noted | merge_main.sh is now on the list of known commands because ship.sh only names it in messages. True today, but if ship.sh ever really runs it, this test will not say so. The same already holds for three other names on the list. | Read ship.sh: the name is only in two refusal texts. |
| D3 | safe-but-noted | With four processors the test makes four copies and uses about 1.08 GB of temp space; the limit is 1.5 GB. It fits, with less room than before (0.22 GB). | Run with four workers under the repo's own temp meter: peak 1,076 MB, all green. |

(C1 of the first report is fixed. My reproduction again, on the fake hub with the real command line: off to on, on to off, and unchanged both ways; fetched, finished but not fetched, running, running with the record lost, fetched with the record lost. 20 cases, 1 job in every one. The switch still reaches the job; `--again` still buys on purpose; another voice setting is still another job; after a failed job the copy can still be tried. The new test covers both directions, with and without the record.)

(What the clean-tree test still catches, old and new alike: each of the 18 scripts it runs writing a tracked file; a new untracked file; a staged change; a command in session.sh or ship.sh that is not on the list; learn.py called without its dry run; check_repo.py reacting to what ship.sh committed. On the real repo both versions run the same 22 commands with the same exit codes, so running side by side cuts no command short. Commands that session.sh end and ship.sh run inside themselves still run in order.)

(Not run: the whole suite, any cloud or paid job. The parts judged in the first report have not changed, and I did not repeat them.)

Verdict: FIX FIRST
