---
name: integration-onboarding
description: Add a new third-party API, MCP server or webhook to a project the standard way (card, registry, secrets location, client, health check). Use when Albert says connect, integrate or add <service>, or asks to "use <API>".
version: 1.0.0
last_verified: 2026-12-09
---
Follow `.claude/agents/integrator.md` steps 1–7. Done means all of these exist:
- [ ] `integrations/<id>.md` card (from the template), with gotchas and a health check
- [ ] A row in `integrations/REGISTRY.md`
- [ ] The secret's location in `SECRETS.md` and the variable name in `.env.example` (never the value)
- [ ] A client that paginates and retries, plus one real verified call
- [ ] A health check wired into `scripts/check_feeds.py`
- [ ] If it supplies data: a feed entry in `data/feeds.yaml`
