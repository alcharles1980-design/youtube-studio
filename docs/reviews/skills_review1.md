Area: review-gates
Reviewed: 38cc8b36582288996407c083d1f5239942f7ad2d
REAL findings: 0
Verdict: PASS

## Findings

| Name | Label | Where | What | Exact fix |
|---|---|---|---|---|
| s1-1 | safe-but-noted | `scripts/skills_lock.py` fingerprint(), `not p.is_symlink()` | A link added to a copied skill is not seen. Ran: `ln -s /tmp/od .claude/skills/yt-seo/refs` (a folder holding a page) and, separately, a link to one file; both times `check` said PASS. The header comment says "the same number comes out of any tool that follows it", but the published method follows links and this code skips them, so the two differ for a skill that has one. No copied skill has a link today. | In check(), fail on any link inside a listed skill ("holds a link: copy the file in"), with one test line. Or say in the comment that links are not covered. |
| s1-2 | safe-but-noted | same function, the `metadata.json` and `__pycache__` skips | An added `metadata.json` or anything under `__pycache__` also passes. This is the published method, and git ignores `__pycache__`, but the page says "A change nobody wrote down fails the test". | One clause in the script's comment: what is not covered (LEARNINGS.md is already named there). |
| s1-3 | cosmetic | `memory/DECISIONS.md`, last three lines | The new heading "outside skills as a reference" was put in above the 03:40 ET line on the narrator's sound, so that voice decision now reads as part of the skills entry. | Move the new heading and its line below the 03:40 line, or give the voice line its own heading. |
| s1-4 | cosmetic | `memory/DECISIONS.md`, the new entry | It names only vercel-labs/skills. Albert's second link (RinDig/icm-architect) and what was decided on it stand only on the reference page. | Add half a sentence: second link read the same day, three ideas kept, see the page. |
| s1-5 | cosmetic | `.claude/skills/skill-authoring/SKILL.md`, step 7 | "A skill from outside: ... first" is the last step, after a blank line, so the thing to do first is read last. | Put the outside-skill pointer at the top of the list; keep the header test as the step after the hooks test. |

## Checks run

All in an own clone under /tmp at the reviewed commit; the work copy was not touched.

1. **Normal clone:** `skills_lock.py check` PASS, exit 0; `tests/test_skill_headers.py` all good, exit 0.
2. **Fingerprints catch:** a changed SKILL.md, an added file, a removed file (humanizer/LICENSE), a whole skill gone, and a skill dropped from the list while INDEX.md still says "upstream": FAIL, exit 1 each time. A link, metadata.json and a file in `__pycache__` are not caught (s1-1, s1-2). A changed file mode is not caught, as in the published method.
3. **write:** a three-word reason is refused (exit 2), an unlisted skill is refused (exit 2), a proper one changes only that skill's entry.
4. **Header test catches:** the old header of `check` from main, an unquoted colon in an agent card, and a missing first line: exit 1 each time, with the file named.
5. **Method:** the three test vectors in the test equal those in vercel-labs/skills README, "Lock File Content Hash".
6. **Affected tests:** a change to skills_lock.py, INDEX.md, a skill page or the lock file each picks test_skill_headers.py. test_affected.py, test_agents_skills.py and test_agents_cards.py pass.
7. **Nothing fetched or run:** the new script and test hold no network or process call; no requirement, workflow or hook changed; no outside file was added.
8. **Repositories:** all five commits match the clones. Licences read: MIT (vercel-labs 1.13.1, mattpocock, icm-architect), Apache 2.0 (hyperframes, with Pro features), Remotion's own. 39 skill pages in mattpocock. MapLibre is listed there as needing no key and free.
9. **"What we left":** usage data is sent by default (README, Telemetry); an update replaces local edits (find-skills page says so); ready-made styles and the frame-by-frame rebuild are both Pro features in hyperframes. True.
10. **Motion ideas:** same-direction cuts in mid-move, one main direction with up and pull-back kept for meaning, stillness before the climax: all in motion-doctrine and cut-the-curve. The 40% of joins is in STYLE_V7.md as said.
11. **icm-architect:** the bound of about 8,000 tokens a step is in SKILL.md and references/core.md; scripts/quotes.py fails a cut that drops a negation. Ours (`pipeline/qa/quote_ground.py`) checks each piece between the dots and never reads what was cut: the page is right. The preview miss is finding v1-1 of voice_sharp_review1.
12. **Studies:** both arXiv abstracts read: 26.1% of 31,132 skills with a weakness; 98,380 skills, 157 confirmed malicious. True.
13. **Reading load, counted again** (rule pages and other .md files named on each card, 4 characters a token; page's figure in brackets, thousands): scriptwriter 63 (58), art-director 81 (75), voice-producer 85 (82), source-researcher 64 (53), render-engineer 62 (55), fact-checker 43 (40), reviewer 32 (29). Mine run 4 to 20% higher; the order of size and the point hold. Code files named on the cards are not in either count. No card has a "do not read" line. Card word counts: 2,165, 1,905 and 1,253, as said.
14. **Words copied:** the six lines added to skill-authoring were read beside writing-for-agents: same ideas, own wording.

## Not run

The full suite; the session and board pages were not checked on the branch (a detached clone has no session file).
