Area: push fast, the hook fails closed
REAL findings: 0
Reviewed: cb51afdfc09ec63e6db2ed57386b2f2997d99a8a

| id | label | file:line | what happens | proof |
|---|---|---|---|---|
| H1 | safe-but-noted | .githooks/pre-push:25,78 (CLEANS unquoted; same on main) | Not a fail-open, but the worst thing found: when TMPDIR holds a space, the cleanup splits the path and runs `rm -rf` on the first piece, a folder that is not the hook's. It happens on every push, green ones too. Not reachable here today: TMPDIR is /tmp and nothing in scripts, pipeline or .claude sets it. Recommended with the next edit of this line: `CLEANS=()`, `CLEANS+=("$D")`, `for c in "${CLEANS[@]}"`. | `TMPDIR=".../my tmp"`, good commit: rc=0, and the sibling folder `.../my` with a subfolder in it is gone. Same result with main's hook. |
| H2 | safe-but-noted | .githooks/pre-push:80,90 (same on main) | A commit that has a local `git replace` record: cat-file and worktree add read the replacement, git sends the original. The hook says it checked fa8c031b; the key goes out. Needs a `git replace` in this clone (there is none: 0 refs under refs/replace). Fix, one line at the top: `export GIT_NO_REPLACE_OBJECTS=1`. | Key commit replaced by a clean one: `[new branch] k_q -> c10`, rc=0, key found on the remote. Main's hook: the same. With the export line: refused, "key-shaped string in docs/zz.md". |
| H3 | safe-but-noted | tests/check_repo.py secret scan (same on main) | The scan reads the files of the pushed tip as checked out. So these go out: a key added in one commit and removed in a later one of the same push; a key file whose .gitattributes gives it `working-tree-encoding=UTF-16`. The pre-commit hook scans each commit when it is made; the hook's text claims only the pushed commit. | Both pushed, rc=0, on the scratch remote (hist, c18). |
| H4 | safe-but-noted | tests/check_repo.py, `except (IsADirectoryError, FileNotFoundError): pass` (same on main) | A tracked file that vanishes from the clean copy during the run (something cleaning /tmp) is skipped in silence by the scan. Needs a race with another program. A FileNotFoundError on a tracked path that is not a symlink should be a failure. | Read, not run. |
| H5 | safe-but-noted | .githooks/pre-push:22 | Run by hand with stdin closed, or with no lines, the hook exits 0. Git always gives it a pipe, so no push goes through this. The hook also has no time limit (same as main): a hung check holds the push, it does not let it out. | `bash .githooks/pre-push <&-`: rc=0. |

Runs of the real hook against scratch bare remotes. "Key" = a commit with the obviously fake Google-shaped key, the folder clean. Except where marked FULL, the pushed commit's test line was cut down to check_repo's own file list and secret scan, to keep each run short; hook, repo_ci.sh and adapter were the real ones.

| Case | Result |
|---|---|
| FULL static check, key, /tmp = 501 MB | refused: key-shaped string (71 s; peak use of /tmp 102 MB) |
| /tmp = 60 MB (pass 1's P1), key | refused: 60 MB free, needs 500 |
| /tmp = 499 MB, good commit | refused: 499 MB free, needs 500 |
| /tmp = 501 MB | good commit pushed; key refused |
| /tmp out of inodes, key | refused: could not be checked out (stops part way through) |
| /tmp filled up while the check runs, key | refused |
| The repo's own disk full, /tmp fine, key | refused: could not be checked out |
| HOME missing; HOME read-only; key | both refused |
| TMPDIR=/nonexist; TMPDIR=/proc | both refused: no temporary file |
| Relative TMPDIR, key | refused |
| Smudge filter that is required and whose tool is missing | refused: smudge filter zz failed |
| Path with a space and a newline, key | refused (main's split list could not open such a file) |
| Path that is not UTF-8, key | refused (the check crashes) |
| Shallow clone (depth 1), key | refused |
| Cone sparse checkout with worktreeConfig; `git -c core.sparseCheckout=true push`; key | both refused |
| Detached HEAD, a commit that is not the checked-out one, key | refused |
| Linked worktree, key | refused |
| Lightweight tag, annotated tag, key | both refused |
| Tag on a tree; a notes ref | both refused |
| Two refs, key in the first or in the second | refused, neither ref created |
| nohup + setsid, no terminal; stdout and stderr closed; key | both refused |
| Hook killed with KILL, TERM, HUP during the check | all refused |
| Scan process killed with -9 | refused |
| Hook sent INT while started in the background (shell ignores INT there) | the check ran to its end, passed, good commit pushed: correct |

Checked and sound:
- P1 is closed: there is no path left that checks this folder in place of the commit. P2's four places now state the right figures.
- Every refusal runs in the main shell, not in a subshell or pipe, so `exit 1` ends the hook. The check's status is taken straight after the subshell; no `|| true` on any check.
- Disk floor: 500 MB against 102 MB measured by me (the page says 104). It protects the clean copy and what the lints write; under it nothing starts, and a disk that fills later still ends in a refusal.
- Secret scan inputs versus main: pattern list, both readers, .gitleaks.toml, the file types and the excused names have no diff. The one change is the file list (`ls-files -z`, check=True): it can only add files (names with spaces or other alphabets) and a failing git now stops the check. For the pushed tip no file leaves the scan: "unchanged" is true for this repo's names today, and stricter for odd ones.
- tests/test_push_fast.py: "push fast ok", 5 s.
- Commits after cb51afdf (HEAD moved to cac1cdb6 while I worked) touch records only: BOARD, learning, MEMORY, sessions, projects STATE, and the queue page ops/asks.yaml. No code.

Verdict: PASS
