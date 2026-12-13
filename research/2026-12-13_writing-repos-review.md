# Review of six outside writing-skill repos (13 Dec 2026), for ideas only

Albert asked for a ChatGPT "master prompt" (autonomous install of documentary-writing skills) to be reviewed rather than run.
We adopted five ideas in our own files and code, and installed nothing. The repos were downloaded as plain files and read by
an agent told to treat them as data; no script from them was run.

| Repo | Licence | What we took (as ideas, in our own words and code) | Notes |
|---|---|---|---|
| ccf/humanize | MIT | Rhythm metrics (sentence-length CV with human baseline ~0.5-0.9, flat runs, opener variety), participial tails, AI-word density baseline (< 3 per 1k words), "fix only what fired; removals over additions; numbers are evidence, not verdicts" | stdlib scanner, no network |
| novincode/creator-skills | MIT | Self-answered questions, fake suspense, mic-drop habit, one-breath spoken sentences, end focus, word budget per minute, story outline shape (promise, question, turns, re-hooks, midpoint flip, planted ending) | `npx`/marketplace install not used |
| slogsdon/skills-writing | MIT (part vendored from addyosmani/clarity, MIT) | False agency, copula avoidance, scorecard with deductions, at most 3 re-scores | written around another person's vault; not installable as-is |
| NoiseMeldOrg/skills | MIT (one file is CC BY-SA Wikipedia text: not copied) | Ten editing passes (hedges, connective tissue, promotional language), vague attribution / quantities | its git hook amends commits; its skill asks to apply itself to all writing unasked: not used |
| bmohan111/claude-skills | no licence (all rights reserved) | Narration idea: each sentence must make sense on its own; don't narrate the picture | its todo-manager installs a login agent running Claude unattended with mail access: avoid |
| jtydhr88/screenwriting-skills | MIT | nothing (Chinese-language screenwriting, not our format) | |

What we built from it: `pipeline/qa/fact_diff.py` (facts unchanged after a rewrite), new checks in `pipeline/qa/ai_tells.py`
(F14-F23), `content/_template/outline.md` (story first), the scorecard in `pipeline/qa/cold_review_prompt.md` (85+ with facts
PASS, max 3 rounds), and `pipeline/qa/benchmark_prompt.md` (blind before-and-after test for any process change).
Word lists in ai_tells.py are our own; no list was copied, so no third-party notice is needed.
