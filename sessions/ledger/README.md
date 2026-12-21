# Session ledger (local only)

`.claude/hooks/lib.sh` writes one CSV here per branch when the Claude Code hooks run: what tools ran, with key-shaped text masked.
Since 15 Dec 2026 these files are NOT kept in git (`.gitignore`: `sessions/ledger/*.csv`): a file that a check writes must not
be a tracked file, or every check leaves the work copy changed (setup review, contract C9). This page keeps the folder in a
fresh clone. The record that matters for a handover is the session file, the retro and the state written by `scripts/state.py`.
