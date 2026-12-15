# Setup review, 14-15 Dec 2026

Albert asked (14 Dec 2026, 22:42 ET) for a full review of the setup by several agents from different angles.

- `00_FINDINGS.md`: the one ranked list (207 findings from eleven reviews), with the owner of each.
- `00_ALBERT.md`: the questions only Albert can answer. The live queue is `ops/asks.yaml` (shown by `python3 scripts/state.py show`).
- `01_` to `11_`: the eleven reviews (cold start, handoff to another AI, the learning loop, the agent team, the pipeline
  code, the machinery, the rule pages, running the channel, security, rights and policy, the post-mortem).
- `builders/`: what each builder did (`fix_*.md` round 1, `fix2_*.md` round 2) and the contracts round 2 was built to.
- `premerge_reviews/`: the fresh review of each builder's round-1 work. All seven said "fix first".
- `final_verification/`: five fresh verifiers on the combined round 2 (`ver_A` to `ver_E`; each named a few must-fix items), then one last reviewer on the final fixes (`ver_G`).
- `REGISTER_STATUS.md`: what happened to each of the 207 findings (closed with proof, partly, open, Albert's), taken at commit e7f1d58, before the last fix pass.

These files are a record. They quote scratch paths under /tmp that no longer exist. Nothing here is a rule: the rules are in `channel/`.
