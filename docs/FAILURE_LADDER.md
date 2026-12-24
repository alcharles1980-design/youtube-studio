# Failure ladder: work never parks on a failure (23 Dec 2026)

Albert, 23 Dec 2026 21:18 ET: "My availability is very limited, so I want you to set a process that you overcome all failed issues in any sense and every sense. So go ahead and incorporate this into our system and structure accordingly."

**Who:** every agent and the main chat. **When:** anything fails (a test, a review, a job, a tool, a push, a step that hangs). The steps below are ours, written to carry out his words.

**This replaces "3 rounds, then me"** (his 21 Dec 22:03 ET answer) as what happens when code, tool or process work keeps failing: nobody stops there to wait for him. It does not change a content gate's round limit (`max_fix_rounds`) or any approval of his.

## The ladder (go down one step only when the one above fails)
1. **Retry once, only if the failure is transient** (setup, network, a cloud job error, a hung step). Name the evidence (log line, exit code, time). Stop only processes you started. A paid job: read its record first, never launch it twice (Q11).
2. **Fix it where it failed, with a test that fails first** (Q3). Read the log before naming a cause; if the cause is unclear, isolate it with the smallest probe that still fails, or try another route (another flavour, a split, a smaller input). A cloud failure is fixed in the cloud and run there again; it never falls back to local at all, silently or openly (R20z; Albert, 22 Dec 2026 21:22 ET).
3. **Failed fix rounds: redesign when the change reaches its limit of failed fix rounds (docs/QUALITY_SYSTEM.md, Q4, holds the number); no further patch.** A FRESH builder redesigns with a different approach: `docs/redesign/<area>.md`, reviewed, then `python3 scripts/fix_rounds.py redesign <area>`. This needs no word from Albert.
4. **Still failing, or more than about half a day of work: route around it.** Ship everything that does not depend on it. Keep the last working path in service. For a cloud step, "route around" means only another cloud route (another flavour, a split, a smaller job) or the last working CLOUD version, never this machine. The main chat raises one ask with the default it chose (`python3 scripts/approve.py raise ... --blocks later --default "(ours) ..."`) and moves on.
5. **Record each such decision** in `memory/DECISIONS.md` (marked ours, with the reason) so he can overrule it later.

**Before more than one builder starts:** `docs/PARALLEL_PREFLIGHT.md`. A push, hook or command silent for 5 minutes is a stall to look into.

A sub-agent that reaches step 3 or 4 reports to the main chat, which starts the fresh builder or raises the ask.

## What still waits for Albert (unchanged)
- Upload, publish or post.
- Spend above a cap: $3 a run, the video budget, the month cap.
- A new or changed CONTENT rule.
- Anything irreversible, such as deleting data or media not verified on Hugging Face.

Each is raised as an ask with a recommended default. The default is **not** acted on until he answers. All other work goes on.

## Never a way to "overcome" a failure
- Weakening, skipping or removing a safety check, a test or a guard to get green.
- Working around a refusal (a permission, a lease, a guard, a hook): stop that step, report it, do the other work.
