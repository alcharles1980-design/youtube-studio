Objective: voice check honours Albert's accept at any round count
Current task: hand back to the main chat for a fresh review
Project: youtube-studio
Branch: ops/accept-early
Started: 2026-12-31
Status: reviewing

## Done
- `pipeline/qa/contract_check.py` (`_accepted_after`, `check_cold_viewer`), `tests/test_accept_early.py`; problem rows P140, P141.
- The brief said `review.py launch` refuses a further round on all three scripts. Measured on 31 Dec 2026 (`engine.round_check(new_round=True)`):
  - Oracle (cold 5, viewer 5 rounds): refuses another cold round and another viewer round.
  - Credo (cold 5, viewer 5): refuses both.
  - Marvell (cold 6, viewer 7): allows cold round 7, refuses viewer round 8 (his yes decides only the kind at the limit).
- So for Marvell the voice check accepts the cold review by his word and demands no round; if round 7 is launched anyway, it counts more rounds than his word saw and a pass is required again.
- Marvell also fails REVIEWED-VERSION: claims.yaml was edited after its fact review. That is correct and not waived.

## Next step
- Main chat: fresh review of `ops/accept-early`.
