# Rules knowledge base (for a new AI or person)

Every rule, lesson and checklist line of this repo, searchable and filtered by agent and stage. Phase 1 (23 Dec 2026).

## Use it

| You want | Command |
|---|---|
| The rules for my role at my step | `python3 scripts/rules.py for <agent> <stage>` |
| An answer to a question | `python3 scripts/rules.py find "voice pace"` (`--domain`, `--stage`, `--k`, `--json`) |
| One rule in full, with every page that states it | `python3 scripts/rules.py show PL110` |
| Rules no check enforces | `python3 scripts/rules.py coverage` |
| Guesses that need a human look | `python3 scripts/rules.py guesses` |
| Does search still find things | `python3 scripts/rules.py eval` (two sets, each must reach recall@10 >= 0.9) |
| Records that no longer match their page | `python3 scripts/rules.py meta-check` (part of `check` and of the handoff check) |

- `<agent>`: a card name in `.claude/agents/`.
- `<stage>`: a number or key from `content/_template/status.md` (3, script, 4b, opening, pictures, voice, render ...), `every`, or for work with no video `ship` / `infra`.
- Domains: infra, ship, money, agents, content, script, facts, audio (voice), imagery, presentation (style), packaging, safety (policy), rights, research, publish.
- Every answer starts `RULESET <hash>`: quote it in a hand-off note so the reader knows which rules you saw.
- `python3 scripts/engine.py brief <agent> <folder>` prints the stage's rules one line each and the cross-cutting ones as ids with short titles. Budget: 120 lines / 2,500 words. Over it, nothing is cut: the brief names the rules past the budget and exits 4 (split the job).

## How it works

- **The pages are the source of truth.** Edit a rule on its page, as before. Domain, stage, agents, status and approval are read from the page at every call.
- **`rules/meta.jsonl` holds only confirmed records** (append-only), each tied to a hash of its page line. When the line changes, the record is **stale**: it is ignored and `rules.py check` fails and names it. A record whose line is gone is an **orphan**; one that says "active" against a page marker is a **conflict**. A record may only take a line out or add detail; it never lifts a page marker.
- **Domain, stage, agents** are guesses from the page section, the id letter and keywords, made live. A guess never hides a cross-cutting rule.
- **Status:** `enforced` (in force, a check names it) or `manual` (in force, you are the only guard); `proposed` or `superseded` (not in force). Page markers: `NOT IN FORCE`, `PROPOSAL` in capitals, `replaces "..."`, `This replaces the N above`, `No longer true`, and a `SUPERSEDED` / `NOT IN FORCE` heading on a reference page. The ordinary word "proposal" is not a marker.
- **Approval:** `albert` only with a pointer to his recorded words (`memory/CORRECTIONS.md` part 1, `APPROVALS.md`, or a `DECISIONS.md` row decided by him); `awaiting Albert` when the page says so; else `ours` (no recorded words found, which is not proof he never said it). His name on a page is not a record. `show <id>` prints the pointer.
- **Checks** are computed live: a tool, test or golden case that names the rule id. A mention is not proof that it blocks. None = `manual`: you are the only guard.
- **Ids:** R13, R18h, F1, V14, PL110 as on the pages; other lines get a prefix (CL box, DL dated line, ST standard, CR correction, HR hard rule, KB reference page) and a hash of their words. A reworded line gets a new id.
- Reference pages (POLICY, RIGHTS, STYLE, voice, VALUE, PACKAGING, QUALITY_STANDARD) are found by `find` and `show`; they are NOT listed by `for`. Read your stage's pages too.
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
- The builder's 33 retrieval cases and review 1's 10 (`rules/retrieval_heldout.json`) have both been read by the builder; the next honest measure needs new questions.
