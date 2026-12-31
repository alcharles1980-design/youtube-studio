Reviewed: be99140a1e4b997c7b5cd04df8e7ef8f1cf81146
Verdict: PASS
REAL findings: 0
Area: review-gates

Scope: `git diff origin/main...HEAD`, 7 files, 268 added lines, none removed. Local origin/main is e55ef6c339ccbb58fad960908137ff30ba025a11 and HEAD contains it. Text only. Read only; no test suite was run.

## Findings

| Finding | Label | Where | What |
|---|---|---|---|
| finding-1 | cosmetic | pipeline/qa/outline_read_prompt.md:20 | no pointer for a second read that also fails |
| finding-2 | cosmetic | .claude/agents/story-editor.md:20 | short form still says "where it is used" |
| finding-3 | safe-but-noted | pipeline/qa/outline_read_prompt.md:15 | names only "the lead person"; a little firmer than its sources |
| finding-4 | safe-but-noted | pipeline/qa/outline_read_prompt.md:13 | a "why" marked as ours still has to rest on stated facts |

**finding-1 - cosmetic.** If the second reader also cannot name the question, a turn or the ending, the prompt says nothing. This is not dangerous: the box must cite "the read that could name them", no such read exists, so the box stays open and no script starts. It cannot close without the read. It need not stay shut either: channel/ENGINE.md:129 (the brake row "A gate fails") says fix and re-run, then send the open issues to Albert at the round limit. docs/FAILURE_LADDER.md is not the right page alone: its line 7 says it does not change a content gate's round limit.
Fix, end of line 20: "If that read cannot either, the box stays open: follow the row 'A gate fails' in channel/ENGINE.md section 5."

**finding-2 - cosmetic.** Prompt line 13 now says "wherever it carries weight". The card's "not marked as ours where it is used" is a loose summary and could be read as the old "at each place".
Fix: "an inference the viewer will not know is ours where it carries weight". The heading of prompt line 13 can change the same way.

**finding-3 - safe-but-noted.** Basis exists: story-editor.md:15 (the title's main character acts at each turning point), the known-flaw on a main character who never acts, and the story standard's section on turning points as scenes. The outline template's table ties turning points to chapters. Two edges: the story standard also allows "the people it happened to" for other video types, and a flip may properly be a reveal from our own sum if the person is tied to it. The reader is given the story standard, so it can judge both.
Optional fix: "what did the lead person (or the people it happened to) face, decide or say?"

**finding-4 - safe-but-noted.** The known-flaws on unsupported links and on an unsourced "because" say: state the facts in order, or cite a source. Marking a guess as ours does not cure those. Item 5 (what a viewer will wrongly conclude from two facts) and the later fact review still catch it, and channel/POLICY.md says opinion is said as ours and rests on stated facts. No change needed.

## The six checks

1. **Both faults closed.** Line 20: the gate can now be met by one further read, only in the case where the first reader could not name the parts the status box asks for. Line 13: matches the known-flaw on repeated attribution (speak it for quotes, a company's boasts and once for our main sum; the source line on screen carries the rest) and says not to ask for repeated labels. Existing basis for marking: channel/VALUE.md:20 ("said as ours"; that row is about our own sum), the scriptwriter card's job line ("our own analysis said as ours") and channel/POLICY.md section D (opinion said as ours). No new content requirement.
2. **Other items.** Pages opened and confirmed:
   - Tell it back: content/_template/status.md:44, channel/FIRST_CUT.md:21, channel/QUALITY_STANDARD.md:92, content/_template/outline.md:72.
   - Item 1, numbers: channel/RULES.md:159 (what it measures, compared with what), and the known-flaws on one figure for two things, one year said as a rule, a changed referent and a comparison across different pairs.
   - Item 3, promises: the outline template's "Ending" (planted in the first third), its "Opens question" column and package promise, and channel/PACKAGING.md:34.
   - Item 4: see finding-3.
   - Item 5: the known-flaws on overclaiming and on unsupported links.
   - Item 6: how to read; bridges, time order and story over lists are existing flaws. It reports confusion and sets no new limit.
3. **Agreement.** The prompt, ENGINE.md:250, both cards and the status box agree on order, on one read and on the exception. ENGINE.md:181 ("its fresh reads") still fits. The diff only adds lines; no existing line changed in meaning.
4. **Second read also fails.** Safe, and covered by an existing page: see finding-1.
5. **Removed tools.** The only mention of either tool name is the row in learning/PROBLEMS.md:129, which says not to rebuild them. Nothing calls or recommends them.
6. **`python3 scripts/state.py check`:** "generated files are current". The work tree was clean.

Note: the request carried no ready-for-review line. The card asks for it for code; this change is text only, so I went on.
