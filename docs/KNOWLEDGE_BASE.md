# Knowledge base: what we have already learned (`scripts/kb.py`)

Ask it before you touch a file or a stage, and when something fails. It reads the pages that already hold the facts (review findings, the
process register `learning/PROBLEMS.md`, Albert's corrections, lessons, design rules); nothing is copied or tracked, so it is never stale.

| Ask | Command |
|---|---|
| words about a problem | `python3 scripts/kb.py search "cost row lost"` |
| before touching a file, a folder or an area | `python3 scripts/kb.py for scripts/ship.sh` (or `money`, `voice`). For an area word it lists what is filed under the area, then how many more items hold the word or its sayings, the REAL review findings and design rules first |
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

Every page the loop's tools write, and how it is covered (swept 24 Dec 2026; `tests/test_kb.py` `test_finding_learning_loop` runs the real
loop in a copy of the tree and requires `check` ok and the lesson found):

| Written by | Page | Covered as |
|---|---|---|
| `scripts/retro.py` | `learning/retros/*.jsonl` | source |
| `scripts/learn.py` | `memory/MEMORY.md`, `memory/ARCHIVE.md`, `memory/CORRECTIONS.md`, `evals/INBOX.md`, a repo skill's `LEARNINGS.md` | source |
| `scripts/learn.py` | `learning/external-skills/<skill>.md` (a lesson for a skill with no `SKILL.md` in the repo) | source (added 24 Dec 2026: before, this page failed `check` and its lesson could not be found) |
| `scripts/learn.py` | `learning/GUARDRAIL_IDEAS.md`, `learning/UPSTREAM.md`, `learning/RESOLVED.md`, `learning/processed.txt`, `learning/QUEUE.md`, `learning/REPORT.md` | named non-source, with the reason |
| `scripts/learn.py` | `.claude/skills/BACKLOG.md` | not a lessons page (candidate procedures and their counts) |
| `scripts/evals.py` | `evals/LESSONS_INDEX.md`, `learning/agents/*.md` | named non-source (generated from the pages above) |
| `scripts/review.py save` | `docs/reviews/*.md`, `ops/fix_rounds.csv`, `evals/gate_log.csv` | the findings ledger (`review_findings.py check docs/reviews`), not this tool |
| `scripts/review_findings.py add` | `ops/review_findings/*.csv` | source |
| by hand | `learning/PROBLEMS.md`, `learning/agent_failures.yaml`, `ops/design_rules.yaml`, the channel pages, `memory/DECISIONS.md`, `memory/APPROVALS.md` | source; the last two named non-sources |

Any other text page that appears under `learning/` or `memory/` fails `check` until it is a source or a named non-source.

- The one step by hand is `review_findings.py add` for a review report: the change id is stated, never guessed. The test above holds it.
- An early attack or a report that is never saved under `docs/reviews/` is checked by nothing: add it yourself.
- A problem nobody writes down is not detectable by any check.

## What the search cannot do
- It matches words and the sayings listed in `ops/kb_synonyms.yaml`, not meaning. A question in other words than the page's can miss.
- It does not know which of two entries is newer or still true; read the date and status (`show <id>`).
- Near-copies (a retro line, its memory line, its inbox row) each take a place unless their words are the same.
- Measured 24 Dec 2026 on 2,265 items (the tree has grown since; the test holds floors, not these figures) (`tests/test_kb.py`, `measure()`): 20 hard questions, the one entry chosen in advance is in the
  top 10 for 16 (first for 6); some entry that answers the question (judged by hand, `ALSO` in the test) is in the top 10 for 20 and first
  for 18. The judging and several synonym groups were made after seeing failures, so those figures flatter it. The two not first
  ("monotonous voice", "robot voice") put pilot lesson PL75 first, which was not added to the judged list afterwards. 15 questions written
  before the ranking was changed: 15 in the top 10, 12 first; these had no judging after the fact, but the new register rows help them.

## What is named when it goes wrong
- `check` exits 2, and `search` and `for` say NOT READ in their first line, when: a source that is required is not there; a file cannot be
  read or holds no item; a row or a bullet cannot be read (the fault gives its line or its words); a key stands twice in a YAML page, or a
  top key is one the reader does not know; one id is used twice with different words or fields.
- One reading layer (`SCHEMA` in `scripts/kb.py`) declares every column and key a reader takes, and its type. A column is known by its
  declared name, or by a header that begins with it before a space or a sign ("status/decision", "agent (who)", "date added"). Named, and
  `check` fails: a table with a column the layer does not know or without a needed one (so also a second table of another shape; none of
  its rows is read); a YAML entry or a retro line with a key it does not know, without a needed one, or with a value of another type (blank,
  a number, a list where words belong); the entries after a faulty one are still read. `tests/test_kb.py` `test_finding_grid` runs every
  declared column and key through every such change (454 cases) and fails when a source kind or a column has no row in it.
- Also named, and `check` fails (found by the builder's sweep of 24 Dec 2026: every real source page by every change of shape;
  held by `test_finding_builder_sweep`):
  - The twelve pages the reader must always read stand in `scripts/kb.py` (`CORE`: reader and pattern). `ops/kb_sources.yaml` must hold
    each as a `required: true` line of that reader: a line removed, its pattern mistyped, `required` taken off or the page given to
    another reader is a refusal ("no source is read"), not a smaller answer.
  - A NUL byte in a page; a table page (inbox, pilot lessons, script flaws, register) from which no table row is read, and any table
    that kept its header and has no row under it; a part heading
    of `memory/CORRECTIONS.md` that is missing or stands twice (the bullets under it would be read as another kind).
  - A retro whose `gotchas`, `gotcha`, `time_lost_on` or `time_lost` holds anything but words, a list of words or a set of named words
    (a number, nothing, a list inside a list): it was read as the word "7" or "null" before.
  - A source file that git still tracks and the folder no longer has (deleted, not yet committed), and one that a commit of this
    history removed (also inside a merge commit itself: `git log -m`) or that `git rm` / `git mv` has staged, and that is not there now
    (a file moved to another name of its pattern is not removed). A removal that is meant is
    stated in `ops/kb_sources.yaml` under `removed:` as `"file": why`. If git cannot say, that is named too.
  - A row of `evals/LESSONS_INDEX.md` whose number is not a number, stands twice, or is not on the pilot page; a NUL byte or bytes
    that are not text in that page.
  - An inbox row whose date is not a day of the calendar written YYYY-MM-DD (`--since` compares dates as written).
- Read the same whatever the case of the letters: the status words (`open`, `check:`, `dropped`, `duplicate`), the index's "tool",
  "test", "check" and the flaws page's `[auto]`.
- The inbox's "seen" is the number in the cell, or one and one more for every "seen +1" that `scripts/evals.py` writes there
  (`test_finding_seen_as_the_writer_writes_it` runs the writer and the reader against each other).
- Every command the tool prints is run by `test_printed_commands` and compared with what its line says ("all of them" shows all of
  them). A wrong argument, an output that is closed, full or not UTF-8, and an error nobody foresaw each end in one named line or in
  silence, never a traceback (`test_finding_attack4_rest`).
- COUNTED and printed, not named: on a table or bullet page, every line that is part of no item (a heading, text outside the tables and
  bullets, a "* " or numbered line, a comment, a "- " line on the inbox, the register or the index, where only rows are items). A lesson
  written there in another form cannot be told from prose, so the first lines of every answer carry the total ("kb: N lines on M pages
  are part of no item") and `check` and `stats` list the count per page: the number moves when such a line is added.
  - What the ledger's own check of its whole folder refuses (`review_findings.read_rows`): one report under two file names, a file
    that is not .csv, a finding row with no id.
- A new key in the retro lines (`scripts/retro.py`) must be declared in `SCHEMA['retros']` (read, or `unread`), or `check` fails.
- A lessons page that no pattern covers fails `check` (`search` does not say). That is: every text page (.md, .yaml, .yml, .jsonl, .json,
  .csv, .txt) under `learning/` or `memory/`, where `scripts/learn.py` and `scripts/retro.py` write; and elsewhere a text page whose FILE
  NAME holds one of these as a whole word, or its plural: lesson, learning, flaw, problem, finding, retro, correction, error, bug, mistake,
  gotcha. Never: a video's own folder under `content/` (but its `audits/`), `docs/reviews/` (the findings ledger holds those), `sessions/`,
  `tests/`. Add the file to `ops/kb_sources.yaml`, as a source or under `not_a_source` with the reason.
- Bullets under the tables of `channel/PILOT_LESSONS.md` and `channel/SCRIPT_FLAWS.md` are items too.
- Those two pages hold old rows with another number of cells than their table. Their ids are listed in `loose:` on the page's line in
  `ops/kb_sources.yaml`. A row outside that list that reads this way is a fault: write a pipe inside a cell as `\|`.

## Columns left out on purpose
`tests/test_kb.py` `test_content_whole` holds, on the real pages, that every non-empty cell of every row, every value of every entry and
every bullet lands whole in one field of an item (a cell that is no field of its own goes into `more`, under its column's name; `show
<id>` prints it and `search` reads it). It names page, row, column and words of any cell that does not. Left out on purpose, and why:
- The index (`evals/LESSONS_INDEX.md`): `lesson`. It is a copy of the pilot page's own words, made by `scripts/evals.py`; "held by" is read.
- The findings ledger: `record`, `round`, `verdict`, `lines`, `sha`, `source`, `commit`, `commit_date`, `date_from`, `ancestors`,
  `descendants`. They place a REVIEW (its round, its size, its commit); `scripts/review_stats.py` counts them. An item is a finding.
- The retro lines: `agent`, `agents`, `correction_flaws`, `correction_refs`, `correction_sources`, `corrections`, `external`,
  `fingerprint`, `guardrail_ideas`, `model`, `outcome`, `procedures`, `project`, `scope`, `skill_feedback`, `skills_used`, `went_well`.
  `scripts/learn.py` reads them and files their lessons on the other pages (inbox, memory, skills' lessons), which are sources here; a
  retro with no gotcha gives no item, so its id, branch and task then describe nothing; the time of day of a retro is not kept, its day is.
- A row read loosely (more cells than its table, listed in `loose:`): its further cells are kept in `more` as "further cells".

## Limits: no word is said
- One file of a pattern removed by a commit, where git's history here does not reach that commit (a shallow copy, as on GitHub's
  runner: `check` prints a NOTE saying so). A source file that is in the folder but git-ignored is not read, with no word. Why it stays: only history knows what a pattern once matched; a tracked list of every
  source file would be edited by every branch that files a retro or a review.
- A row or a bullet deleted or reworded; an optional column or key cut together with its cells (the words are gone from the page itself);
  a value replaced by other words of the right type (it is read as written). Why: the page itself no longer holds the words, and the
  reader has no earlier copy to compare with; git's diff is the guard. Also: a bullet wrapped in an HTML comment; a row whose bars became tabs. A table row inside a code
  fence, indented as code or inside an HTML comment IS read as an item.
- Under the tables of the two channel pages only "- " bullets are items: a "* " bullet or a numbered line there is not read. A plain
  sentence before the first bullet of `memory/MEMORY.md` is not read. (Both are counted: see "COUNTED and printed" above. Nobody
  compares the count with yesterday's; it is a number to notice, not a refusal. Why not a refusal: every page holds prose, headings
  and procedure lists (214 such lines on 10 pages on 24 Dec 2026), and nothing in a line tells a lesson from prose.)
- A row with one bar too many in a cell AND one cell missing at its end has the right number of cells and is read shifted.
- Words are a to z, digits and the underscore: a word with an accent is cut at the accent, and other scripts are not matched.
- A lesson line folded into the pilot lesson or inbox row it names is shown under that item (`show <id>`); the item takes the newest
  date and the files of its folded lines.
- The register writes no year: a row's year is taken from the row order (a month earlier in the year than the row before = the next
  year), so a row put out of order gets a wrong year.
- A source line ADDED to `ops/kb_sources.yaml` beyond the twelve the reader insists on (today: `learning/external-skills/*.md`) whose
  pattern matches no file and is not `required` reads nothing, with no word.
- `export --out` writes in place (a reader during the write can see a cut file) and prints what was not read on stderr only; it will
  overwrite any file it is given. `index` cuts a line at 110 characters with no mark.
- A finding id written twice in one design rule counts twice in its "seen".
- `ops/fix_areas.yaml`: an area with no patterns, or an area name that is a number, reads clean: `for <area>` then matches by the area
  word alone. `ops/kb_synonyms.yaml`: `groups: []` or an empty group reads clean: no synonyms are used. Why: neither loses an item;
  both pages only widen what a question finds, and an empty list is a valid one.
- `ops/fix_rounds.csv` belongs to the fix-rounds tool; `scripts/review_stats.py` reads four of its columns (date, event, real, source) for
  one cross-check line and no total comes from it. Named: one of those columns missing or renamed, a count that is no number, bytes that
  are not text. Printed as INCOMPLETE or DISAGREE: a changed count or source. With no word: a row with a cell fewer or more, a row
  twice, a second header line, a changed `event` cell (the row leaves the cross-check), a file with its header only. Why: the file's
  own shape is checked by its own tool (`scripts/fix_rounds.py`), and a cross-check that compares nothing changes no number of the ledger.
- A sentence of plain text under a table is not an item.
- A row listed in `loose:` that is damaged further, while it keeps two cells.
- A retro's lessons under another name than `gotchas`, `gotcha`, `time_lost_on` or `time_lost` are not read.
- A correction from Albert is found only after `learn.py` has run (it writes `memory/CORRECTIONS.md`).
- A new lessons page whose name holds none of the words above. A pattern added to `not_a_source`, or an id added to `loose:`, also silences the
  matching fault (`required: true` cannot be taken off one of the twelve pages).
- At session start (`scripts/session.sh`): a `kb.py` that is not there prints nothing, and one cut by the 30 second limit prints the
  heading and nothing more; `for` itself gives up after 10 seconds with "kb: no answer within 10 s" (measured 24 Dec 2026 on this machine
  under load: 150 targets in 2.7 s, after the list of files became one call instead of one per target). One with a syntax error prints a few lines of traceback. None of them stops the start.
