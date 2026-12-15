---
description: Wrap up this session so another chat or AI can continue cold
---
1. `python3 scripts/state.py write` (regenerates the session file, state.json, the Now block of STATE.md and the board from the engine and git), then `python3 scripts/state.py check` must pass. Hand-write only under the notes heading ("## Notes (hand-kept; the generated part above wins...)"). If `check` says there is no objective or task, run `python3 scripts/state.py objective "<objective>" --task "<task>"`.
2. Run the **archivist** agent for the hand-kept layers (decisions, gotchas, CHANGELOG, retro).
3. Commit to the working branch and push. Finish with the one-line next step (the generated "Next step") and the commit hash.
