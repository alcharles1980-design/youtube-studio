# The later change: how v7 compares with our written rules (design, 31 Dec 2026)

Start from branch `ops/style-v7-rules` (702d1a71). It holds the hand-made table of 102 rows, the check, the list of misses and six questions.

## What went wrong, five rounds, one root
A person read the pages and copied rule values by hand. Every round found another place that states the same rule differently.

| Round | Commit | REAL | Faults |
|---|---|---|---|
| 1 | 33fe64c0 | 5 | our own bands printed as boxes to tick; a report-only check shown as "enforced"; an 11th founder quote hidden; the pilot floor dropped and the still limit not named; old thumbnail orders left on ten pages |
| 2 | 0cbed12c | 3 | still-time question gave 5 s, not 5, 6 and 12; card question left out the 2.5 s row; five pages answered the open portraits question |
| 3 | 2247b800 | 1 | "no rule sets them" was untrue: RULES.md:9 sets scene length and pictures a scene, and our band was looser |
| 4 | 15a9b574 | 2 | speech, chapters and length have a second value in the outline sheet and the blueprints; the 14-word average sentence had no row |
| 5 | 702d1a71 | 5 | opening pictures (SCRIPT_FLAWS:151), a fourth hook value (blueprints, 20 s), the 50% transition share (variety_check.py:27) and figures in a sentence (number_meaning.py:268) missed; seven numeric rules in no row |

## The design
1. **Extract.** `scripts/rule_numbers.py` reads every source: `channel/*.md`, `channel/blueprints/`, `content/_template/`, `.claude/agents/`, `.claude/skills/`, `pipeline/qa/*_prompt.md`, `imagery_targets.json`, `ops/engine.json`, and number constants and comparisons in `pipeline/qa/*.py`, `pipeline/voice/*.py`, `scripts/*.py` (read with `ast`). For each number with a unit or a counted noun it writes: page, line, words, value, unit, direction (at most, at least, range, about), date. A folder it does not know is an error, never a silent skip.
2. **Sort, once each.** `channel/rule_numbers.yaml` gives each number a topic (hook length, still time) or `not a style rule` with a reason. It is keyed by a hash of the line's words, so an edited line must be sorted again. No value is typed here: values come only from step 1.
3. **Generate.** Topic + every value found = one row, every value shown with its page. Two values = "our pages disagree"; the script never picks a winner. A replaced value needs the page's own words that replace it. "No rule" is printed only when the topic has no number at all.
4. **Judge.** The check reads the generated rows and the v7 numbers in `channel/style_v7.json`. It reports only: meets all, meets some, meets none, not measured. No band of ours exists while a topic has a number.
5. **Ask.** Questions to Albert are printed from the rows (all values, pages, v7's value; the default is "keep"). No question is written by hand. The six topics to raise: rules v7 differs from, our bands, card time, founder quotes, still time, portraits. Portraits has no number: list every page line on real people by word search (at least RULES R6, POLICY.md:192 and :225, and scene_check.py credit types).

## Tests that make the five faults impossible
- A number in any source with no entry in `rule_numbers.yaml` fails, naming page and line. Edited line = stale hash = fails.
- The table and the questions must equal what the script makes now, byte for byte.
- **Golden cases:** all places named in the five reviews (about 25) must be found by the extractor. They must fail on an empty extractor first. Spelled-out numbers ("three chapters", "every 1-2 s") are among them.
- Seed test: put an unknown number on a page, in a template and in a linter in a scratch copy; each must fail.
- Held-out proof: a fresh agent, not shown the table, lists 30 numeric rules from the pages; all 30 must have a row.
- No page outside the generated table may state a comparison with v7 (`tests/test_style_v7.py` holds this for the style pages today).

## Known limit and order
The extractor sees numbers, not meaning: step 2 stays human or agent work, so a wrong topic is still possible. The table prints each line's own words beside its topic, so a reviewer can see it. Expect several hundred numbers; sort them in one pass.
Order: extractor and golden cases, sorting, table, check, questions. Review after the sorting, before any question is raised.
