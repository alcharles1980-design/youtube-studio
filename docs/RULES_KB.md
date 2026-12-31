# Rules knowledge base (for a new AI or person)

Every rule, lesson and checklist line of this repo, searchable and filtered by agent and stage. Phase 1 (23 Dec 2026).

## Use it

| You want | Command |
|---|---|
| The rules for my role at my step | `python3 scripts/rules.py for <agent> <stage>` |
| An answer to a question | `python3 scripts/rules.py find "voice pace"` (`--domain`, `--stage`, `--k`, `--json`) |
| An example from the model film (SpaceX v7) | `python3 scripts/style.py find "<words>"`; `find` also prints the three nearest under the rules |
| One rule in full, with every page that states it | `python3 scripts/rules.py show PL110` |
| Rules no check enforces | `python3 scripts/rules.py coverage` |
| Guesses that need a human look | `python3 scripts/rules.py guesses` |
| Does search still find things | `python3 scripts/rules.py eval` (scores each set on its own; see "How far search is proven") |
| Records that no longer match their page | `python3 scripts/rules.py meta-check` (part of `check` and of the handoff check) |

- `<agent>`: a card name in `.claude/agents/`.
- `<stage>`: a number or key from `content/_template/status.md` (3, script, 4b, opening, pictures, voice, render ...), `every`, or for work with no video `ship` / `infra`.
- Domains: infra, ship, money, agents, content, script, facts, audio (voice), imagery, presentation (style), packaging, safety (policy), rights, research, publish.
- Every answer starts `RULESET <hash>`: quote it in a hand-off note so the reader knows which rules you saw.
- `python3 scripts/engine.py brief <agent> <folder>` prints the stage's rules one line each and the cross-cutting ones as ids with short titles. Budget: 120 lines / 2,500 words. Over it, nothing is cut: the brief names the rules past the budget (split the job). Exit codes of `brief`: 0 fine; 1 the video is held; 4 over the budget; 5 held and over the budget.

## How it works

- **The pages are the source of truth.** Edit a rule on its page, as before. Domain, stage, agents, status and approval are read from the page at every call.
- **`rules/meta.jsonl` holds only confirmed records** (append-only), each tied to a hash of its page, the heading it stands under and the line. When the line changes or moves to another section, the record is **stale**: it is ignored and `rules.py check` fails and names it. A record whose line is gone is an **orphan**; one that says "active" against a page marker is a **conflict**. A record may only take a line out or add detail; it never lifts a page marker.
- **Domain, stage, agents** are guesses from the page section, the id letter and keywords, made live. A guess never hides a cross-cutting rule.
- **Status:** `checked` (in force, a check names it) or `manual` (in force; no check, or one that only reports: you are the only guard). What a check does with a finding is said only by `pipeline/qa/check_modes.json` (blocks, blocks in some cases, reports only); a check not listed there is shown as "blocking not recorded"; `proposed` or `superseded` (not in force). Page markers: `NOT IN FORCE`, `PROPOSAL` in capitals, `replaces "..."`, `This replaces the N above`, plain wording on a rule, hard-rule or dated line (`R20q is superseded`, `supersedes R20q`, `replaces R20q`; not when the sentence is negated, conditional, a proposal, quoted or "in part"; flaw and lesson rows describe incidents and retire nothing), `No longer true`, and a `SUPERSEDED` / `NOT IN FORCE` heading, which retires its own lines and the sections under it (a heading with no lines of its own also retires the sections after it, up to a higher heading or a line `<!-- end of SUPERSEDED ... -->`). The ordinary word "proposal" is not a marker.
- **Approval:** `albert` only with a pointer to his recorded words. His quoted words are read from `memory/APPROVALS.md` and `memory/CORRECTIONS.md` part 1 only. A rule id is cited only where it is the subject: a flaw tag in `CORRECTIONS.md`, or a `DECISIONS.md` row he decided that opens "Rule Rn" or "Video rules Rn-Rm". Mentions, range end-points, `SUPERSEDED` rows and page lines that are questions to him cite nothing. `awaiting Albert` when the page says so; else `ours` (no record found by these rules, which is not proof he never said it). `show <id>` prints the pointer.
- **Checks** are computed live: first the files the rule's own line names (`check: `tests/test_x.py``; a file that does not exist counts for nothing), then a tool, test or golden case that names the rule id (in a test, an id inside a string that writes page text, such as `**R20q Old**` or a table row, is test data and does not count). A mention is not proof that it blocks. None = `manual`: you are the only guard.
- **Ids:** R13, R18h, F1, V14, PL110 as on the pages; other lines get a prefix (CL box, DL dated line, ST standard, CR correction, HR hard rule, KB reference page) and a hash of their words. A reworded line gets a new id.
- Reference pages (POLICY, RIGHTS, STYLE, voice, VALUE, PACKAGING, QUALITY_STANDARD) are found by `find` and `show`; they are NOT listed by `for`. Read your stage's pages too.
- The v7 style checklists (`channel/STYLE_V7_CHECKLISTS.md`) are served by `for` to the one agent and stage in their heading, first in the list. Examples are in `channel/style_v7_examples.yaml`; they are not rules and have no status.
- Search is SQLite FTS5 (BM25), with a small pure-Python BM25 where FTS5 is missing. No model, no network.

## When you add or change a rule

1. Write it on its page (`channel/ONE_RECORD.md`: one record per rule).
2. `python3 scripts/rules.py check` names any record the edit made stale. Read the line, then append a fresh one.
3. To confirm a value or retire a line: `python3 scripts/rules.py confirm <id> key=value ...`, for example
   `python3 scripts/rules.py confirm DL-3245871e superseded_by=DL-e6911bd2 evidence="ops/engine.json max_fix_rounds 7"`
4. Add a case to `rules/retrieval_eval.json` for a new lesson; run `python3 tests/test_rules_kb.py`.
5. `python3 scripts/rules.py build` (the `CURRENT_RULES.md` view).

## Not done yet

- AGENTS.md lines other than the hard rules, `docs/*`, `memory/DECISIONS.md` and `memory/CORRECTIONS.md` are not indexed.
- No conflict check between pages (two pages, two numbers), no proof that an agent read its list, no embeddings.

## How far search is proven

- **The 0.9 target is unproven for new questions.** The builder wrote and tunes on `rules/retrieval_eval.json`, and has read review 1's set (`rules/retrieval_heldout.json`), so neither measures a question nobody has seen. Review 2 asked 12 new ones and got recall@10 0.83 (FTS5), below the target.
- It stays unproven until a set written by someone else and not read by the builder is scored: put it in `rules/retrieval_unseen.json` (same shape; `ids` is accepted as another name for `expect`); `eval` scores it apart and does not fail on it.
- A reviewer's set exists outside the repo: the private Hugging Face dataset `Greattests/youtube-studio-media`, folder `private_evals/`. A builder does not open or copy it.
- A builder who reads that file's questions or misses has used it up: it then counts as seen.

