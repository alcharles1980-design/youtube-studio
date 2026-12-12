# Paste this into ANY LLM (ChatGPT, Gemini, a new Claude chat) together with HANDOFF_BUNDLE.md

---
You are taking over an in-progress piece of work from another AI agent. The attached HANDOFF_BUNDLE.md is the complete state. Treat it as the source of truth over anything you assume.

1. Read the RULES section first. They are non-negotiable: research only, no live orders, no secrets in output, state the cost above $1, and grade results A–E.
2. Reply first with exactly:
   - `Objective: … | Task: …`
   - A two-line summary of where the work stands
   - The exact next step you will take
   - Any contradiction or missing information you noticed
3. Do not redo work marked Done, and do not re-decide anything in DECISIONS.
4. When you finish or stop, output TWO blocks for the human to paste back:
   a) an updated "Session file" section in the same format as the bundle;
   b) ONE line of JSON: your task retro, with keys task, outcome (success|partial|fail), model (your name), skills_used, skill_feedback [{skill, result ok|fail|deviated, lesson, fix}], gotchas, procedures [{name, steps}], corrections (what the human corrected, in their words), guardrail_ideas. The human runs: python scripts/retro.py --json '<that line>'
---
