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
- Ranking: the item's own words count twice; a curated page (pilot lesson, design rule, register row, script flaw, agent failure) ranks above
  a raw line that says the same; a saying of the query ("double charge") found as another saying of its group ("pay twice") ranks higher.
- Search is by words, not meaning. Other words for the same thing are in `ops/kb_synonyms.yaml`: add a group when a search fails for want
  of a word. Every search is logged in `WORK/kb/queries.log` (not tracked) with its top hit.
- A new lesson goes into the page where its kind already lives (not here). A new source file that matches `ops/kb_sources.yaml` is read by
  itself; `check` names lesson-like files that no pattern covers.
- An id starting `h:` is a hash of the words: it changes when they are edited, so never store it.
- Not covered: what nobody wrote down, chat and session notes, review reports never saved to the findings ledger.
- Needs PyYAML (`requirements-agent-team.txt`). An external hand-off bundle carries the list but no JSON-lines copy.
- A tracked copy of the index on main comes later (after the tool that rebuilds generated pages on a merge); do not commit one now.

## How something new gets in (the self-learning step)
Nothing is generated or copied, so whatever is written into a source page is found by the next question.

| New | Written by | In the knowledge base | What fails if it is missing or unreadable |
|---|---|---|---|
| Review finding | the reviewer's report, saved by `python3 scripts/review.py save` into `docs/reviews/`, then **`python3 scripts/review_findings.py add docs/reviews/<name>.md --change <id>`** | the ledger file that `add` writes | `tests/test_review_findings.py` (`test_finding_real_tree`): a saved report that is in neither the ledger nor `ops/review_not_counted.yaml`; the message holds the command |
| Problem | a row added to `learning/PROBLEMS.md` (`learning/LOOP.md`) | the row, at once | `tests/test_kb.py` (`test_real`): a row or column that cannot be read |
| Correction from Albert | `python3 scripts/retro.py --correction ...` then `python3 scripts/learn.py` | the line in `memory/CORRECTIONS.md` | `python3 scripts/learn.py --verify-corrections`; `test_real` |
| Lesson | the retro (`learning/retros/`), `memory/MEMORY.md`, a skill's `LEARNINGS.md`, the channel pages | by the patterns in `ops/kb_sources.yaml` | `test_real`: a source that cannot be read, or a page named like a lessons file that no pattern covers |

- The one step by hand is `review_findings.py add` for a review report: the change id is stated, never guessed. The test above holds it.
- An early attack or a report that is never saved under `docs/reviews/` is checked by nothing: add it yourself.
- A problem nobody writes down is not detectable by any check.

## What the search cannot do
- It matches words and the sayings listed in `ops/kb_synonyms.yaml`, not meaning. A question in other words than the page's can miss.
- It does not know which of two entries is newer or still true; read the date and status (`show <id>`).
- Near-copies (a retro line, its memory line, its inbox row) each take a place unless their words are the same.
- Measured 24 Dec 2026 on 2,265 items (`tests/test_kb.py`, `measure()`): 20 hard questions, the one entry chosen in advance is in the
  top 10 for 16 (first for 6); some entry that answers the question (judged by hand, `ALSO` in the test) is in the top 10 for 20 and first
  for 18. The judging and several synonym groups were made after seeing failures, so those figures flatter it. The two not first
  ("monotonous voice", "robot voice") put pilot lesson PL75 first, which was not added to the judged list afterwards. 15 questions written
  before the ranking was changed: 15 in the top 10, 12 first; these had no judging after the fact, but the new register rows help them.

## What is named when it goes wrong
- `check` exits 2, and `search` and `for` say NOT READ in their first line, when: a source that is required is not there; a file cannot be
  read or holds no item; a row or a bullet cannot be read (the fault gives its line or its words); a column the reader takes is renamed; a key stands
  twice in a YAML page, or a top key is one the reader does not know; one id is used twice with different words or fields.
- A file named like a lessons file that no pattern covers fails `check` (`search` does not say). The names looked for are: lesson, learning,
  flaw, problem, finding, retro, correction, error, bug, mistake, gotcha. Add the file to `ops/kb_sources.yaml`, as a source or under
  `not_a_source` with the reason.
- Bullets under the tables of `channel/PILOT_LESSONS.md` and `channel/SCRIPT_FLAWS.md` are items too.
- Those two pages hold old rows with another number of cells than their table. Their ids are listed in `loose:` on the page's line in
  `ops/kb_sources.yaml`. A row outside that list that reads this way is a fault: write a pipe inside a cell as `\|`.

## Limits: no word is said
- One file of a pattern removed (one ledger file, one retro, one skill's `LEARNINGS.md`): nothing knows what it held. Git history is the guard.
- A row or a bullet deleted or reworded; a bullet wrapped in an HTML comment; a row whose bars became tabs.
- A sentence of plain text under a table is not an item.
- A row listed in `loose:` that is damaged further, while it keeps two cells.
- A part heading of `memory/CORRECTIONS.md` deleted: its bullets are read as part of the part above (words kept, kind changes).
- A retro's lessons under another name than `gotchas`, `gotcha`, `time_lost_on` or `time_lost` are not read.
- A correction from Albert is found only after `learn.py` has run (it writes `memory/CORRECTIONS.md`).
- A new lessons page whose name holds none of the words above. A pattern added to `not_a_source`, `required: true` taken off, or an id added
  to `loose:` also silences the matching fault.
- At session start (`scripts/session.sh`): a `kb.py` that is not there prints nothing, and one cut by the 30 second limit prints the
  heading and nothing more. One with a syntax error prints a few lines of traceback. None of them stops the start.
