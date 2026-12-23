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
| Does search still find things | `python3 scripts/rules.py eval` (pass: recall@10 >= 0.9) |

- `<agent>`: a card name in `.claude/agents/`.
- `<stage>`: a number or key from `content/_template/status.md` (3, script, 4b, opening, pictures, voice, render ...), `every`, or for work with no video `ship` / `infra`.
- Domains: infra, ship, money, agents, content, script, facts, audio (voice), imagery, presentation (style), packaging, safety (policy), rights, research, publish.
- Every answer starts `RULESET <hash>`: quote it in a hand-off note so the reader knows which rules you saw.
- `python3 scripts/engine.py brief <agent> <folder>` already prints your `for` list, whole.

## How it works

- **The pages keep the text.** Edit a rule on its page, as before. Nothing here copies it.
- **`rules/meta.jsonl`** holds one record per line: id, domains, stages, agents, date, pointer to Albert's words. Append-only: a later line for the same id changes the earlier one.
- Records with `"guessed": true` were made by the script from the page, the id letter and keywords. Treat domain / stage / agent as a guess until a record with `"guessed": false` is appended.
- **Status** is `active`, `proposed`, `superseded` or `retired`. It comes from an explicit record if there is one; else from the page's markers (`NOT IN FORCE`, `PROPOSAL` in capitals, `replaces "..."`). The ordinary word "proposal" is not a marker.
- **Checks** are computed live: a tool, test or golden case that names the rule id. A mention is not proof that it blocks. None = `manual`: you are the only guard.
- **Ids:** R13, R18h, F1, V14, PL110 as on the pages; other lines get a prefix (CL box, DL dated line, ST standard, CR correction, HR hard rule, KB reference page) and a hash of their words. A reworded line gets a new id.
- Reference pages (POLICY, RIGHTS, STYLE, voice, VALUE, PACKAGING, QUALITY_STANDARD) are found by `find` and `show`; they are NOT listed by `for`. Read your stage's pages too.
- Search is SQLite FTS5 (BM25), with a small pure-Python BM25 where FTS5 is missing. No model, no network.

## When you add or change a rule

1. Write it on its page (`channel/ONE_RECORD.md`: one record per rule).
2. `python3 scripts/rules.py seed` (appends records for new lines).
3. To set a status or fix a guess, append one line, for example:
   `{"id": "PL107", "status": "active", "guessed": false, "basis": "why"}`
4. Add a case to `rules/retrieval_eval.json` for a new lesson; run `python3 tests/test_rules_kb.py`.
5. `python3 scripts/rules.py build` (the `CURRENT_RULES.md` view).

## Not done yet

- AGENTS.md lines other than the hard rules, `docs/*`, `memory/DECISIONS.md` and `memory/CORRECTIONS.md` are not indexed.
- No conflict check (two pages, two numbers), no proof that an agent read its list, no embeddings.
- The retrieval cases were written by the builder of the search; someone else should add cases.
