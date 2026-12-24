# Knowledge base: what we have already learned (`scripts/kb.py`)

Ask it before you touch a file or a stage, and when something fails. It reads the pages that already hold the facts (review findings, the
process register `learning/PROBLEMS.md`, Albert's corrections, lessons, design rules); nothing is copied or tracked, so it is never stale.

| Ask | Command |
|---|---|
| words about a problem | `python3 scripts/kb.py search "cost row lost"` |
| before touching a file, a folder or an area | `python3 scripts/kb.py for scripts/ship.sh` (or `money`, `voice`) |
| one item in full | `python3 scripts/kb.py show <id>` |
| counts | `python3 scripts/kb.py stats` |
| is everything read | `python3 scripts/kb.py check` |
| the whole list / JSON lines for retrieval | `python3 scripts/kb.py index` / `export --out FILE` |

- **Read the first lines of every answer:** they say how many items were read and name anything that was not.
- Search is by words, not meaning. Other words for the same thing are in `ops/kb_synonyms.yaml`: add a group when a search fails for want
  of a word. Every search is logged in `WORK/kb/queries.log` (not tracked) with its top hit.
- A new lesson goes into the page where its kind already lives (not here). A new source file that matches `ops/kb_sources.yaml` is read by
  itself; `check` names lesson-like files that no pattern covers.
- An id starting `h:` is a hash of the words: it changes when they are edited, so never store it.
- Not covered: what nobody wrote down, chat and session notes, review reports never saved to the findings ledger.
- Needs PyYAML (`requirements-agent-team.txt`). An external hand-off bundle carries the list but no JSON-lines copy.
- A tracked copy of the index on main comes later (after the tool that rebuilds generated pages on a merge); do not commit one now.
