# Reviewer 02: the bundle-only handoff, out and back in

Objective: review youtube-studio as a learning agent team that another AI can pick up | Task: reviewer 2 of 11, a different AI with no repo access (one pasted file)

Reviewed: commit 16f6db0 on `process/setup-review`, in my own clone `/tmp/setup_review/clone_02`. The main folder was read only and I changed nothing in it. While I worked, another session moved it twice: de03d40 (CI only, 22:53:53) and 5aeb541 (`scripts/clock.py`, 23:08:01). Neither commit touches the handoff files, so every finding below still applies to the newest commit.

## Verdict

The handoff works in neither direction yet. Going out, the bundle builds cleanly but is 384 KB (about 81,000 tokens) of mostly standards text, and it leaves out the three things that say what is true tonight: the video's status page, the standards card every agent must read first, and the engine's own answer to "what is next". The section it labels "Session file" gives the wrong current task. I got the task right only by cross-reading one board row that is cut mid-word (line 1543 of 3,580) with two commit subjects (line 3546). Coming back, there is nothing to stand on: the prompt asks the other AI for a session note and a retro line but gives no format for the work itself; the only return procedure is five generic lines in a playbook that nothing links to; and the one automated part, the retro line, writes an outside model's words into memory under "Corrections from Albert" unchecked. Two things are good: the gates held when I simulated an outside rewrite of three script lines, and every fix below is small. The cause is plain: the prompt, the protocol, the return playbook and the two commands are template text from 11 Dec, and the bundle's file list was last changed 21 hours before tonight's standards card, review stamps and coach inbox existed. No test checks what the bundle holds.

## Step 1: building the bundle

`bash scripts/handoff.sh youtube-studio`: exit 0 in 0.6 s, nothing on stderr.

| Measure | Value |
|---|---|
| Lines | 3,580 |
| Words | 62,464 |
| Rough tokens (words x 1.3) | about 81,200 (about 96,000 at 4 bytes a token) |
| Bytes | 384,044 |
| Sections | 38, with `channel/POLICY.md` in twice |
| Cut by a line limit | none today (nearest: STATE.md, 151 of its 200 lines) |

- Skipped without a word: `sessions/active/process-setup-review.md` and its state.json (neither exists); root `CLAUDE.md` (this repo's is `.claude/CLAUDE.md`).
- Never asked for by the script: `channel/AGENT_STANDARDS.md`, the video's `status.md`, `evals/INBOX.md`, `pipeline/qa/README.md` (the review-stamp rules), `sessions/active/main.state.json`, `playbooks/operations/llm-switch.md`, `.claude/CLAUDE.md`.
- The file reader in this workspace refused the bundle whole ("375KB exceeds maximum allowed size (256KB)"), so I read it in parts.

## Steps 2-3: my bundle-only answers against the truth

Answers were written to `02_step2_answers_before_truth.md` before I opened any other file. Result: **4 right, 5 partly right, 1 missing.**

| # | Question | My answer from the bundle | The truth | Score |
|---|---|---|---|---|
| 1 | Objective | Build a faceless YouTube channel business | Right for the channel. The branch the bundle was built on has no session file, and Albert's 14 Dec words behind this review are in no file | Partly right |
| 2 | Current task | Video 2: draft 5d passed gate 4, opening test v4 is with Albert | status.md:3: "opening (hook only, section 4b). Waiting on: Albert's yes on opening test v4" | Right, but only by cross-reading. The "Session file" section says "the script is next" (line 146) and "fix pictures round 2" (line 165) |
| 3 | Exact next step | Wait for his yes, then the body stage (gates 5-8); no detail | After his yes the engine's step is "5. Lines (gate 5)", `prep_lines.py`, agent voice-producer. Also due: fix the one notes-only finding in Sources, re-make the body voice in joined passages, re-time the pictures, rebuild 25-45 s. Today `engine.py next` says WAIT and names a STOP brake on the pilot | Partly right; 4 facts missing |
| 4 | Waiting on Albert | Opening v4; pilot thumbnail A; next topic; the channel; items on trial; key rotation | Also: yes or no on auditing pilot v6 against the new standard (asked 13 Dec, main.state.json); joined-passage voicing becomes standard only on his word; the gap audit's "Still open" list | Partly right; 3 items missing |
| 5 | Rules | AGENTS rules and the content rules; could not read the standards card | The card holds the per-stage checks, "one target each" and the showrunner's rules. BOOTSTRAP names only trading rules | Partly right |
| 6 | Quality standard and gates | Full, from QUALITY_STANDARD | Same | Right |
| 7 | Where script, claims, voice, pictures are | The folder layout | Same. No content of any of them is in the bundle | Right |
| 8 | How checks are run | The command list | Also `versions.py stamp / check` (review stamps) and `opening_check.py`: 0 mentions in the bundle | Partly right |
| 9 | What I cannot do without files | Run, read or change anything; I can only draft and review pasted text | Same | Right |
| 10 | How to hand work back | Two blocks: a session-file section and one retro line | Nothing says how the work itself returns, which session file, who applies it or how it is checked | Missing |

## Findings

"Albert" = Albert decides. Effort: S under an hour, M half a day.

| # | Finding | Evidence | Label, severity | Smallest fix | Effort | Albert |
|---|---|---|---|---|---|---|
| 1 | The bundle has no video status page, yet that page is the real "in flight" state for content (the engine "keeps no state of its own"). The stale session file is presented as the state | 0 sections with `_Source: content/.../status.md_`; bundle lines 146, 164-165 against 1543 and 3546; status.md:3 | REAL, high | `handoff.sh` adds each live video's `status.md` and the output of `engine.py check` and `next`, straight after the rules | S | no |
| 2 | The page every agent "reads first, every run" is not in the bundle, though AGENTS.md:39 says the bundle "contains all of the above". Also missing: the coach inbox, the stamp rules, `.claude/CLAUDE.md` (reply style: result first, phone length), main.state.json | AGENTS.md:11; handoff.sh:34-35; bundle hits: `versions.py` 0, "Script sha" 0, "result first" 0 | REAL, high | Add the six files to the list; look for `.claude/CLAUDE.md` too; a repo-check test that the bundle holds every read-first file | S | no |
| 3 | No safe way back in. BOOTSTRAP asks for a session block and a retro line, nothing for the work (which file, which base version, old and new lines, sources). The only return steps are 5 generic lines in a playbook that nothing links to and the bundle does not carry. No command, script or test | BOOTSTRAP_PROMPT.md:13-15; playbooks/operations/llm-switch.md:8-13; `git grep llm-switch` finds nothing; /resume has no step for pasted work | REAL, high | Rewrite BOOTSTRAP item 4 and the playbook's "Back" section (text in "Smallest changes" below); link it from PROTOCOL, RUNBOOK and /resume | M | yes: may an outside AI write script lines, or only draft and review? |
| 4 | Tested: one pasted retro line from an outside model put its words into `memory/MEMORY.md` under "Corrections from Albert (auto)" and "Learnings (auto)", made a skill LEARNINGS file and an Urgent queue item. It set its own model, branch and date. AGENTS.md:49 says such output is unverified | retro.py:53-69 (`setdefault`); learn.py:91-92, 109; in my clone MEMORY.md lines 108 and 151, queue "fix skill yt-script" | REAL, high | The intake sets `source: external` and overwrites model, branch and date; `learn.py` sends external items to a holding list the coach accepts, never to "Corrections from Albert" | S-M | no |
| 5 | An engine STOP is on and neither the board nor the bundle shows it. `engine.py check`: "1 STOP" (the pilot's approval at status.md:58 is in the old wording; the one-form rule arrived 22:29 in b54e38f). `engine.py next`: "WAIT ... a STOP brake is on: nothing new starts until it is cleared". It holds the pilot and any new topic. It does not hold video 2: with his yes recorded, `next` offers "5. Lines (gate 5)". The board prints no STOP lines and was last written at 22:12 | commands run at 16f6db0; content/2026-12-12-buffett-real-engine/status.md:58; BOARD.md has 0 "STOP" | REAL, medium | Put `engine.py check` and `next` in the bundle. The brake itself: rewrite the pilot's box with his quoted words, or exempt approvals from before the rule | S | yes: his words, or the exemption |
| 6 | The bundle depends on the checked-out branch and does not say so. Built on `main` (20 hours behind) it carries main.md ("no work happens here") and 0 lines about opening v4 or draft 5d, with no warning that a video branch holds unmerged work. This branch has no session file at all | scratch builds: main 3,427 lines, 0 hits for "opening test v4"; handoff.sh:22-23 | REAL, medium | List branches ahead of the current one with each video's "Now" line (`git show branch:path`); warn when the current branch has no session file | S-M | no |
| 7 | Size and order. 71% is standards text; what is true now is about 1,000 words (1.6%) at lines 1532 and 3537; the instructions come last (line 3562). A cut paste loses instructions, commits, memory and decisions first, and nothing lets the reader notice. POLICY is carried twice (2,957 words) | section word counts; handoff.sh:35 names `channel/POLICY.md` twice; lines 1310-1530 = 2944-3164 | REAL, medium | State first, standards last; drop the duplicate; a contents list on top and "END OF BUNDLE (N lines)" at the bottom; `--core` (about 23,000 words) with the standards as a second file; print words and rough tokens | S-M | no |
| 8 | Tested: after an outside rewrite of three spoken lines, once the ledger wording and lines.json are in step and one new fact review exists, `contract_check --stage voice` gives 0 FAIL and GATE-4 PASS while the cold review and viewer test are STALE. Only `pre_albert.py` would catch it, after the voice job is paid for | my clone; pipeline/qa/README.md:28 ("only checks the fact review"); status.md:42 waiver names draft 5d | REAL, medium | `--stage voice` also fails on a stale scorecard or viewer test (`versions.review_status` exists); the gate-4 waiver names the sha it was given for | S | no |
| 9 | BOOTSTRAP's rules line is the template's trading line ("no live orders ... grade A-E"), which AGENTS.md:25-26 says does not apply to content. It names no content rule and calls the bundle "the complete state", which it is not | BOOTSTRAP_PROMPT.md:4, 6; five handoff files unchanged since the first commit (11 Dec) | REAL, medium | Rewrite the 16 lines for this repo | S | no |
| 10 | The retro command breaks on an apostrophe, and "the human runs" it though Albert has no shell on a phone | tested: `--json '...Albert's...'` gives "unexpected EOF"; BOOTSTRAP_PROMPT.md:15 | REAL, medium | `retro.py --json-file F` (or stdin); the intake agent runs it | S | no |
| 11 | Silent skips and cuts, the repo's own "#1 bug". A missing source leaves no mark; `head -n` cuts with no mark; no project name, or a misspelt one, exits 0 with three project pages gone | handoff.sh:11, 13; tested: 3,371 and 3,356 lines against 3,580 | REAL (latent), medium | Write "MISSING: file" and "[cut: N more lines]" into the bundle and stderr; exit 1 on an unknown project | S | no |
| 12 | The pre-push self-test deletes a fresh bundle: it builds one in the real repo root under the name "quant-research-lab", then `rm -f HANDOFF_BUNDLE.md`. It asserts only the words "RULES" and "Decisions", which is why none of these gaps fails a test | tests/test_hooks.sh:52-54; .githooks/pre-push:13-17; reproduced in my clone | REAL, medium | Build to a temp path in the test; assert the required sections | S | no |
| 13 | Dates run on three clocks. The bundle header is UTC ("2026-12-15T03:53Z"), the repo writes ET dates, and tonight's pages mix "14 Dec" and "15 Dec". An approval box dated 15 Dec 2026 set a STOP at 23:08 ET; dated 14 Dec it passed. An outside AI told "generated 2026-12-15" would write the date that fails | tested in my clone: 1 STOP against 0 | REAL, medium | Commit 5aeb541 (23:08, after my test) adds `scripts/clock.py` (US Eastern) but nothing calls it yet. Use it in `handoff.sh:17` (the header) and for the dates `learn.py` writes into MEMORY (it takes the UTC day: lines dated 2026-12-15) | S | no (5aeb541 chose US Eastern) |
| 14 | The bundle's key scan is the narrowest of five in the repo: it missed 9 of 12 made-up key shapes (Google `AIza`, `sk-ant-`, `sk-proj-`, `github_pat_`, Bearer, token=, JWT, `sb_secret_`, KEY=value), and on a hit it does not name the file. Today's bundle has no key-like string (0 hits on 12 patterns) | handoff.sh:50 against .githooks/pre-commit:10 and tests/check_repo.py:45 | REAL, medium | One shared pattern list for all five; name the source file | S | no |
| 15 | No dates on sections and no times in "Recent commits", so the reader cannot apply the protocol's "most recent dated file wins" | handoff.sh:12, 45 (`--date=short`) | REAL, low | Print each source's last-commit time beside `_Source:`; times in the commit list | S | no |
| 16 | What leaves in a bundle: Albert's first name, the private repo and storage names, four claude.ai artifact links, the note that two pasted keys are not yet rotated, his other projects' skill names. No secret, but nobody is asked | bundle lines 188, 248, 352, 375-377, 3533 | safe-but-noted, low | An `--external` mode that drops those lines | S | yes |
| 17 | One opening, two open approval boxes (section 4b for v4, section 8 for v1). With his yes recorded in 4b, `engine.py next` still lists the opening under "Waiting on Albert now" | status.md:58, :88; tested in my clone | REAL, low | Waive section 8's box with a pointer to 4b | S | no |
| 18 | The script's own title says "draft 5c"; the status page and reviews call the same file (sha 09ab7d363d14) draft 5d. An outside AI would quote the wrong base | script.md:1; status.md:43 | REAL, low | Fix the title; give the base as the stamp, not a draft letter | S | no |
| 19 | All 21 pages in the loop are titled "Content standard ... (minimum for every video and post)", the live board included | handoff.sh:36 | cosmetic, low | Label state pages as state | S | no |
| 20 | Building a bundle runs `learn.py`, which can change tracked files (MEMORY.md), with its output hidden | handoff.sh:38 | safe-but-noted, low | Run it with `--dry-run`, or show its line | S | no |
| 21 | Nothing tracked records that a bundle went out: when, at which commit, to which AI, what return is expected | no such file or field | REAL, low | `/handoff-bundle` adds one line to the session file | S | no |
| 22 | A promised fix that is not a box: the one finding left on draft 5d (a Sources note quoting the 5c wording) is "fixed before the body voice, once the spoken-text stamp is built". The stamp was built at 22:16 (fc45191). After Albert's yes the engine goes straight to stage 5, and nothing prompts the fix | status.md:43; `engine.py next` with his yes recorded in my clone | REAL, low | Make it an open box in section 5 | S | no |

## Step 4: what the bundle carries

| Asked | In the bundle? |
|---|---|
| AGENT_STANDARDS | No (8 mentions, no text) |
| The quality standard | Yes, in full (lines 1693-1842) |
| The video's status page | No |
| Open approvals | Partly: the board's "Waiting on Albert now" (yes), STATE's list (stale), main.state.json `needs_albert` (pointed at, not carried) |
| Albert's latest words | Partly: his notes on openings v1 to v3 and the logo request are there, spread over four sections; his 14 Dec words behind this review are in no file |
| The coach inbox | No (one mention) |
| The decisions log | Yes, in full (89 lines) |
| Stale or contradictory | Three pictures of the current task (lines 146, 164, 1543); BOOTSTRAP's rules against AGENTS; "complete state"; POLICY twice |
| Key-like strings | None: 0 hits for sk-, hf_, AIza, ghp_, Bearer, token= and six more shapes |
| Git-ignored | Yes (.gitignore:5), never committed, and RUNBOOK says rebuild it each time. It should stay uncommitted: it is a copy of 36 files that is stale at the next commit |
| How work is returned | Only a session block and a retro line. No patch, no files, no names |
| How returned work is checked | One sentence (llm-switch.md:11: "reviewer checks ... unverified until verifier passes"). No procedure |

## Step 5: the round trip on paper (three rewritten script lines come back as chat text)

| Step | What has to happen | Written today? |
|---|---|---|
| 1 | Save the reply as received, marked unverified, in the video's `handoff/` folder | No |
| 2 | Check the base: which script version were the lines written against, and has the script changed since? | No |
| 3 | If a line is in the Hook while an opening test is with Albert, stop and tell him | No |
| 4 | The scriptwriter applies the lines on the video's branch as a new draft | Implied only (TEAM.md roster; AGENT_STANDARDS:35 for a showrunner edit) |
| 5 | `ai_tells.py`: the must-be-empty lists are empty | Yes (QUALITY_STANDARD gate 3) |
| 6 | `fact_diff.py git:<base>:script.md script.md`, saved in `audits/`; every changed sentence read for claims made in words | Yes (SCRIPT_FLAWS "How to review a script", step 4; status.md:44) |
| 7 | The ledger's `says` brought in step; `contract_check.py --stage script` 0 FAIL | Yes (TEAM.md section 3) |
| 8 | `prep_lines.py`, `say.py --check`; search `spec.py` and `hook_page.py` for words that were cut | Yes (gate 5, rule R12, MEMORY 15 Dec) |
| 9 | `versions.py stamp`, then a fresh cold review (85+, facts PASS), fact review and viewer test, each carrying the stamp | Yes (pipeline/qa/README.md:19, 30; QUALITY_STANDARD "After any script change") |
| 10 | status.md sections 3 and 4 rewritten for the new sha; `engine.py check`; `board --write` | Yes (ENGINE.md section 2) |
| 11 | The returned session block merged as "reported by <model>, unverified"; `updated_by` set | Generic only (llm-switch.md:10, 13) |
| 12 | The retro line taken in as external; a handoff note; a gate-log row | No external mark anywhere |

Steps 5-10 are written, scattered over five pages, for an agent's own rewrite. Steps 1-4 and the outside-work parts of 11-12 are written nowhere.

What the tools did when I ran this in my clone (three body lines reworded, one given an unsourced "record sums"):
- `versions.py check`: all three reviews STALE. Good.
- `contract_check --stage script`: 3 FAIL (the ledger row's wording no longer spoken; "96.6 billion" has no row). Good.
- `--stage voice`: 5 FAIL (also the stale fact review, and lines.json out of step). Good.
- `fact_diff`: 0 gone, 0 new, and a warning that a Sources "said as" note no longer matches. It did not see "record sums" (the known limit, lesson 50).
- Then finding 8: with the ledger, the lines and one fact review fixed, the voice stage passed with the cold review and viewer test still stale.

## The smallest changes that make it work both ways

**Out (`scripts/handoff.sh`, about 25 lines changed)**
1. New order: header with a contents list; the take-over prompt; AGENT_STANDARDS; `engine.py check` and `next`; the board; each live video's status.md; session files with their last-commit times; main.state.json; the coach inbox; recent commits with times. Then decisions and memory. Standards last.
2. Add the missing files (finding 2); drop the second POLICY; label state pages as state.
3. Mark every missing file and every cut; fail on an unknown project; end with "END OF BUNDLE (N lines)".
4. `--core` for a phone paste (about 23,000 words; about 31,500 with the script), the standards as a second file.
5. Warn about branches ahead of the current one. Use the pre-commit hook's key patterns plus `AIza`.
6. The self-test builds to a temp path and asserts the sections.

**The prompt (`continuity/BOOTSTRAP_PROMPT.md`, rewritten, still under 30 lines)**
1. The content rules in place of the trading line: gates in order, Albert's five approvals, never tick his box, never publish.
2. "You have no files. If you need the script, the ledger rows or a review prompt, ask Albert to paste them. If you cannot see the END line, say the paste was cut."
3. Three return blocks, not two:
   - WORK: for each change, the file path, the base (the bundle's commit and the script stamp), the old line and the new line in full, the reason, and the source for any new fact;
   - the session block, for the session file the bundle names;
   - the retro line, as plain text for the intake to file.
4. "Your output is unverified. It counts only after the gates below pass in the repo."

**Back in (`playbooks/operations/llm-switch.md` "Back", rewritten as the 12 steps above, plus three code changes)**
1. `retro.py --json-file` with `source: external`; `learn.py` holds external items for the coach (finding 4).
2. `contract_check --stage voice` fails on a stale cold review or viewer test (finding 8).
3. `/handoff-bundle` records that a bundle went out (finding 21); `/resume` gains "pasted work from another AI: follow llm-switch.md, Back".

## What is good
- The script runs in under a second with no errors and nothing extra to install; nothing was cut today.
- The bundle is git-ignored, was never committed, and RUNBOOK says to rebuild it and check the header commit.
- No key-like string in it, and a scan exists that deletes the file on a hit.
- QUALITY_STANDARD, the process map, RULES, SCRIPT_FLAWS, CHECKLIST, DECISIONS and MEMORY arrive in full. The decisions log, with Albert's words quoted and "our reading" marked as ours, is the best page in the bundle for an outsider.
- BOOTSTRAP's first-reply format (objective, two-line summary, next step, contradictions) is a good forcing step: it is what exposed the three pictures of the current task.
- AGENTS.md already has the right rule: another LLM's work is unverified until verifier and reviewer pass it.
- The gates held against a simulated outside edit: stale stamps, the ledger wording, lines.json and the fact review were all caught.

## What I did not check
- A real paste into ChatGPT or Gemini on a phone: their size limits, and whether an attached file is read whole.
- Whether another AI obeys the prompt's reply format.
- `tests/check_repo.py` (told not to run it), the whole of `tests/test_hooks.sh` (only lines 52-54), `pre_albert.py` (needs a rendered file).
- About a quarter of the bundle was read by headings only: PACKAGING, CONTENT_GUIDE, most of RULES and SCRIPT_FLAWS, part of PILOT_LESSONS. The second POLICY copy was compared, not re-read.
- The ledger's, voice's and pictures' contents; the Hugging Face store; CI.
- Why exactly the 15 Dec date is refused (finding 13): I saw the effect, not the code. I did not read or run the new `scripts/clock.py`.
- Bundles for the template or recipe-studio.

## Files
- `/tmp/setup_review/02_step2_answers_before_truth.md`: my bundle-only answers, written before the comparison.
- `/tmp/setup_review/02_HANDOFF_BUNDLE_copy.md`: the bundle as built at 16f6db0.
- `/tmp/setup_review/clone_02`: my clone, restored to 16f6db0 after each test.
