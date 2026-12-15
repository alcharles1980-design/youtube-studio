# Cold read of fix/state @ 2ead5c8 (reviewer, before opening truth_state.md)
Source: `python3 scripts/state.py show` in /tmp/setup_review/rc_A (checked out as branch fix/state; first run in detached HEAD printed "branch detached-2ead5c8").

(a) Branch purpose / exact next step: NOT KNOWABLE from show.
  - "Objective: (no objective written: add an 'Objective:' line under "## Notes (hand-kept)" in sessions/active/fix-state.md)"
  - "WARNINGS - no session file for branch fix/state" and "generated state is STALE (sessions/active/fix-state.md ...)".
  - The only NEXT shown is the engine's global one: "NEXT (agent): ASK: Ask Albert which topic starts next. The launch order says #31: The SpaceX IPO".
  The builder's own branch committed no session file for itself.
(b) Videos:
  - buffett-real-engine: "10. Package (gate 11) | WAITING ON ALBERT"; next = Albert decides thumbnail A wording (board line, status.md:75); owner Albert.
  - nvidia-jensen-huang: "4b. Opening (hook only; gate 9 ...) | WAITING ON ALBERT"; next = Albert's yes/notes on opening test v4 (status.md:58); owner Albert.
(c) Waiting on Albert, in order (show prints 7 of 37, "(+30 more)"): financial-promotion-check (10 Dec), cadence (11 Dec), advanced-features, audit-pilot-v6, channel-settings, create-channel, end-card-hold (13 Dec) ... full list via `engine.py next` / ops/asks.yaml; plus "which topic starts next" (#31 SpaceX).
  Note: ordering is by date then alphabetical id, so the two asks that actually block video work (nvidia-opening-v4, pilot-thumbnail-a) are NOT in the 7 shown.
(d) May run now without Albert: "CAN RUN WITHOUT ALBERT - buffett-real-engine: Safety and policy check (gate 11b) ...". But status.md:76 itself says "Re-run both after Albert's decision" -> this is wrong/misleading; in practice nothing on either video can move. The engine's NEXT is itself an ASK of Albert.
(e) Five things NOT to do (from show's pointers + AGENTS.md / status pages):
  1. Never tick a box with **Albert** in it (status.md "his own words only tick this box").
  2. Do not start topic #31 without Albert's word (NEXT: ASK; PRODUCTION_PROCESS step 0b).
  3. Do not upload/publish: channel does not exist (board: "The channel does not exist yet").
  4. No paid run over $1 without approval; no secrets pasted/committed (AGENTS.md).
  5. Do not start lines/voice/pictures for NVIDIA before the opening is approved (asks.yaml nvidia-opening-v4 "nothing after it starts until he says yes").
