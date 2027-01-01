# Outside skills: what is out there, what we took, how to take more
Albert, 1 Jan 2027 01:53 ET, on github.com/vercel-labs/skills: "Add this to our repo as a skills reference and go ahead and review and take what will help us give me a report on your findings". (The rest of this page is ours.)
Read on 1 Jan 2027 as text. Nothing was installed or run, and no text was copied: ideas in our own words (`channel/QUALITY_STANDARD.md` section 5).

## What was read
| Repository | At commit | Licence | What it is | For us |
|---|---|---|---|---|
| vercel-labs/skills 1.13.1 | d39719a6 | MIT | an installer and updater for skills (`npx skills`), a directory (skills.sh), one skill: find-skills | the lock file idea; where to look |
| mattpocock/skills | 558baad3 | MIT | 39 working skills for coding agents | `writing-for-agents`: the best page we have found on writing skills and agent cards |
| heygen-com/hyperframes | 010bcf21 | Apache 2.0; some features paid | films made from web pages, the way ours are | motion and cut craft: `.agents/skills/motion-doctrine`, `cut-the-curve` |
| remotion-dev/skills | 82b4a2d8 | Remotion's own licence: read it before any use | films made with React | `remotion-maps`: a list of ways to film a map, one of them with no key and no cost (MapLibre) |

## What we took (in force)
1. **Headers a strict reader accepts.** Two of our own skills failed: `check` and `yt-video-research` had an unquoted colon, so a strict reader saw no description and would never offer them. Fixed; `tests/test_skill_headers.py` holds it for every skill and agent card.
2. **Fingerprints of copied skills.** `.claude/skills/outside.lock.json` and `scripts/skills_lock.py`: source, commit, licence and a fingerprint of the twelve skills we copied. A change nobody wrote down fails the test.
3. **How to write for an agent.** Added to `.claude/skills/skill-authoring/SKILL.md`.
4. **How to take in an outside skill safely.** Below.

## To try, each on one passage, before it becomes a rule (Albert decides)
- **Cuts that carry the movement across:** when a scene slides out to the left, the next comes in from the right at the same speed; the cut falls while both move. In SpaceX v7, 40% of the joins slide, wipe or rise (`channel/STYLE_V7.md` v7.32). Row in `channel/ANIMATION_IDEAS.md`.
- **A still moment before the big number.** Same page.
- **A map in a film** (a data center, a shipping route) with MapLibre. Its map data has its own licence and credit line: a row in `channel/RIGHTS.md` first.
- **Shorter agent cards.** Ours are long: showrunner about 2,170 words, art-director about 1,900, voice-producer 1,250. What only some runs need belongs on a page the card points to. One card first, through the coach's test loop (`evals/README.md`).

## What we left
- **The installer and find-skills.** It sends usage data by default, and one command can replace local edits. Our skills live in this repo and change only after a review.
- **Ready-made styles and frame-by-frame copies of other people's films** (hyperframes, paid): we make our own.
- **hyperframes or Remotion as our film maker.** Our renderer already does this, and the style to follow is SpaceX v7.

## Taking in an outside skill: the steps
1. Look for it at skills.sh or on GitHub. A number of installs says it is popular, not that it is safe.
2. Clone it into its own empty folder outside this repo. Read every file, the scripts too. Run nothing.
3. Stop when it: fetches and runs something, asks for a key, sends data out, tells the agent to ignore rules or hide something, or holds text you cannot read (encoded, invisible).
4. Licence: note it in `channel/RIGHTS.md`. No licence, or a paid one: ideas only.
5. Prefer the idea in our own words, in a skill we have. Copy a whole skill only on Albert's yes.
6. Copied: pin the commit, keep the licence file, add the row to `.claude/skills/INDEX.md` ("upstream <commit>, <licence>") and the entry to `outside.lock.json`, then `python3 scripts/skills_lock.py write <skill> "<why>"`.
Why so careful: a study of 2026 found a weakness in about one skill in four (arxiv.org/abs/2601.10338); another tested 98,380 skills and confirmed 157 as malicious (arxiv.org/abs/2602.06547).

## Read on 1 Jan 2027: RinDig/icm-architect (Albert's link; commit 8bc2f56, MIT; read only, nothing copied or run)
A method for laying out a folder so one agent can work from it: numbered steps, one short contract per step, a check at the end of each. Most of it we have: AGENTS.md as the entry file, files as the memory, a check at every gate, generated status pages, rule pages kept apart from each video's files.
- **Worth taking, first: a short contract per step that also says what NOT to read.** Its bound is about 8,000 tokens a step. Measured here on 1 Jan 2027, the pages each of our cards names: scriptwriter about 58,000 tokens, art-director 75,000, voice-producer 82,000, source-researcher 53,000, render-engineer 55,000, fact-checker 40,000, reviewer 29,000; none has a "do not read" line. Plan: one contract page for one stage (files in, files out, the check, what to leave alone, rules from `scripts/rules.py stage`), tried through the coach's test loop (`evals/README.md`) against today's card: the same faults caught, fewer tokens. The other cards only if it holds.
- **Worth taking: "what else moves if you change this".** A short list for our most shared files (the narration, the render, the engine): what a change hits and what it does not. On the day it was read, a review found the preview had been missed when the voice sound changed: that list would have named it. `scripts/affected.py` does this for tests only.
- **Worth taking, small: a quote cut must not drop a "not".** Its quote checker fails a cut ("...") that removes a negation. Ours checks words against the source and has no such check.
- **Left:** its folder layout (numbered stage folders, a contract file in every folder): moving our folders would break hundreds of paths for no gain. Its graph viewer and its company map: no use here.

## Read on 1 Jan 2027, evening: fifteen video tools (Albert, 17:02 ET: "Review these and take and install and save whatever we can use to help us do things better etc")
Ten were cloned into an empty folder outside this repo and scanned (no hidden text, nothing that fetches and runs by itself in what we took); their skill pages were read where they could matter to us. Nothing of theirs was run. The other five (yt-dlp, whisper, remotion, hyperframes, the directory) were judged from their own pages or from what we use already.

| Tool | Licence | Verdict |
|---|---|---|
| Barty-Bart/motion-graphics (3d83d98) | MIT; its sounds CC0 | **Installed: 99 recorded sound effects**, `channel/sounds/cc0/`, sources in `channel/sounds/sources.csv`. Ours were made in code, and our film bodies have none. A sample on the Credo opening (a whoosh at three turns, a soft hit on three numbers, a pop on list lines) went to Albert: "No, I don't like these sounds" (1 Jan 2027 17:15 ET). Saved, not used; he may look at other types later |
| iart-ai/motion-skills (eaa7341) | MIT | **Installed: two skills**, `chart-animation` and `animation-principles`, our note on top |
| AgriciDaniel/claude-shorts (a369fad) | MIT | **For Shorts, when they start:** score a passage on hook 30%, stands alone 25%, emotion 20%, value 15%, payoff 10%; cut only where a sentence ends and a pause is measured, 0.3 s after the last word. Its face tracking and Remotion captions: no use here |
| kajisho5/ffmpeg-skill (79cd9ec) | MIT | **For Shorts, when they start:** captions spelled from our script and timed by the voice, a check against a platform's limits, one picture per spoken line to compare words and pictures. Sends no usage data by its own privacy page. Not installed: our checks cover long films |
| openai/whisper | MIT | Already in use: our listening checks run Whisper models in the cloud |
| heygen-com/hyperframes | Apache 2.0 | Read this morning (above); same way of making films as ours. About 450 ready blocks: look there for how a transition or a map is built |
| remotion-dev/remotion | its own licence, free for an individual or a company of up to 3 people | Not needed: it would replace a renderer that works |
| yt-dlp | Unlicense | Not installed. YouTube's terms do not allow downloading its videos, and we never reuse others' footage; rivals are studied through transcripts and the watch tool |
| CloudAI-X/threejs-skills (9dd1234), Impertio-Studio/Three.js package (6c190f0) | MIT | Not installed: 42 skills every session would carry, for 3D we don't use. If a film needs a globe or a 3D object, take the first one (r188, kept current) |
| kurbaitaev/ghost-editor (d686153) | MIT, with parts from others | For talking-head phone videos, which we don't make. One idea: a news-style rundown that opens a film and comes back ticked off at the end |
| ychoi-kr/claude-ffmpeg-skill (b88cb5c) | MIT | A list of common FFmpeg commands; nothing we lack |
| mattypark/Motion-graphics-skill (5db5896) | none given, "all rights reserved" | Nothing taken |
| LPengYang/MotionClone (8b3d937) | none given | Nothing taken: research code from 2024-25 that copies the movement of someone else's video |
| zhuyansen/awesome-claude-video-skills | not read | A directory: a place to look |

**In use from now on** (Albert, 17:15 ET: "use whatever is applicable to help us do things better, more efficiently, straight away"), first on the Oracle and Anthropic body pictures; finished pictures are not redone for it:
- choose the chart from the shape of the data, so the point shows before a label is read;
- one thing moves at a time; slow down at the turning point; hold the final state 2 to 3 seconds;
- a counted number eases to its end and its digits keep one width;
- before any picture is paid for, read the plan as one line per spoken sentence with its picture beside it, and fix what does not match there.
**To try on one film first:** a rundown that opens a film and comes back ticked off at the end.
