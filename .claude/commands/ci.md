---
description: Show CI (GitHub Actions) results for this repo, with the failing step and error lines
argument-hint: [branch]
---
Run `bash scripts/ci_status.sh "" $ARGUMENTS`. Reply with the failures first (workflow · step · cause · fix), then one line for what passed. If a failure is expected (for example a secret not set yet), say so rather than fixing it.
