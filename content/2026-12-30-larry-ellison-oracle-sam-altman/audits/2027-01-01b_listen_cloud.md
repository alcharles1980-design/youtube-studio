# Sound checks in the cloud: commit b2e9a7e143b3, run larryellison-check-20270101T204450-03b2cb, 18.1 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: DONE (1034 s): voice/narration.wav sha256 5a1cd08970a8b5bcacfbdbeb44e83fd8e65fb59ece154c81d14bc00db00ef003: 2027-01-01_v2_quotes_joins.md: quotes: 5 of 32 under 1.00; joins: 22 of 76 under 1.00
- listen_close: DONE (147 s): voice/body.wav sha256 0968f7d06f410531e0ee4191beea61cbee448ff0fe903a98fb86a63fcd89115a: 2027-01-01_listen_close.md: Close listen (medium.en): 2 of 11 date / name sentences not heard in their spoken form
- listen_body: DONE (325 s): voice/body.wav sha256 0968f7d06f410531e0ee4191beea61cbee448ff0fe903a98fb86a63fcd89115a: 2027-01-01_listen_body.md: Listen-back check: 35 of 170 sentences to listen to (worst first)
- scrap_check: DONE (124 s): voice/narration.wav sha256 5a1cd08970a8b5bcacfbdbeb44e83fd8e65fb59ece154c81d14bc00db00ef003: 2027-01-01_v2_scrap_check.md: SCRAP CHECK: PASS: 0 scraps or cut words in 77 takes of narration.wav
- monotony: DONE (5 s): voice/body.wav sha256 0968f7d06f410531e0ee4191beea61cbee448ff0fe903a98fb86a63fcd89115a: 2027-01-01b_monotony_body.md: Result: FLAT
- listen_hook: DONE (35 s): voice/hook_mix.wav sha256 48896e34c2a0c579e9df9c1102f6903c1a3745e15b6a0bad7174a021a874a3e2: 2027-01-01_listen_hook.md: Listen-back check: 1 of 5 sentences to listen to (worst first)
- listen_hook_close: DONE (4 s): voice/hook_mix.wav sha256 48896e34c2a0c579e9df9c1102f6903c1a3745e15b6a0bad7174a021a874a3e2: 2027-01-01_listen_hook_close.md: Close listen (medium.en): 0 of 0 date / name sentences not heard in their spoken form
