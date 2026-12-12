# Project registry: the planner and router read this first

| Project | Folder | Repo | Visibility | Live? | Key rule |
|---|---|---|---|---|---|
| agent-team-template | projects/agent-team-template | agent-team-template (template, private) | private | — | this structure; changes tested, then synced to all repos |
| AI Research Lab | projects/quant-research-lab | quant-research-lab | private | research only | five forecasts, A–E grading, no live orders |
| AQA | projects/alpha-quant-analytics | alpha-quant-analytics (PUBLIC) | **PUBLIC** | yes | free-plan Supabase, full sweep, security check before push |
| The cycles bot | projects/cycles-bot | — | private (mbot) | **LIVE MONEY** | agents never change settings; Albert applies them |
| Positive Minds CMS | projects/positive-minds-cms | positive-minds-cms | **PUBLIC** | yes (children) | update all three devdocs on every change |
| Easy Recipes Made Simple | projects/recipe-studio | recipe-studio | **PUBLIC** | content | error checklist updated after every post |
| Private Banking Mastery | projects/private-banking-mastery | private-banking-mastery | private | yes | official sources + fact-check; deploy only to its own Netlify project |

Each folder has PROJECT.md (charter). STATE, ROADMAP, RUNBOOK and CHANGELOG come from `_template/` when work starts there.

Install into a **PUBLIC** repo with `--public` (scrubs key locations and project ids).
