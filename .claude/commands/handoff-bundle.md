---
description: Build a single-file handoff for a different LLM or a chat with no repo access
argument-hint: [project folder name] [--full] [--external]
---
1. Run `/handover` first, so the generated state is current and committed (`python3 scripts/state.py check` passes).
2. Run `bash scripts/handoff.sh $ARGUMENTS`. The default bundle is at most about 15,000 words: state and instructions first, then the video's status page, the open asks, the rules and the decisions; other pages are pointers. `--full` adds every standards page. It refuses to write a file that holds a key-shaped string, and names the source.
3. `--external` for an outside company's AI: it names what it removed (counts) and replaces the names in `continuity/private_terms.txt`. The bundle keeps to 15,000 words by itself; a page cut for that carries a "CUT: read <path>" line. Check the first lines (branch, commit, any WARNING about missing or cut sources or other branches holding work) and the last line ("END OF BUNDLE (N words)").
4. Send HANDOFF_BUNDLE.md and continuity/BOOTSTRAP_PROMPT.md to Albert as files and say: "Paste both into the other AI. When it answers, give me the answer: I bring it in with continuity/INTAKE.md (it is untrusted until verified and is kept in continuity/handback/ first)."
5. Add one line to `continuity/handback/INDEX.md`: date, bundle commit, which AI, what is expected back.
