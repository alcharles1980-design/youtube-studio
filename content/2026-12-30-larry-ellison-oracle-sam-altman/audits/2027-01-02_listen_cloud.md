# Sound checks in the cloud: commit 4e553e7fe476, run larryellison-check-20270102T171635-f121b0, 22.9 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: DONE (1296 s): voice/narration.wav sha256 dbb804e45665de44c08b401e95ba9ce2d2ca5d016b1999027fa8c19081d01208: 2027-01-02_v4_quotes_joins.md: quotes: 4 of 32 under 1.00; joins: 22 of 76 under 1.00
- listen_close: DONE (1249 s): voice/body.wav sha256 0e25d254dc836eace2291a565bfeef9187ad8919511857aadfa2127f34518886: 2027-01-02_listen_close.md: Close listen (medium.en): 8 of 95 date / name sentences not heard in their spoken form
- listen_body: DONE (355 s): voice/body.wav sha256 0e25d254dc836eace2291a565bfeef9187ad8919511857aadfa2127f34518886: 2027-01-02_listen_body.md: Listen-back check: 25 of 171 sentences to listen to (worst first)
- scrap_check: DONE (118 s): voice/narration.wav sha256 dbb804e45665de44c08b401e95ba9ce2d2ca5d016b1999027fa8c19081d01208: 2027-01-02_v4_scrap_check.md: SCRAP CHECK: PASS: 0 scraps or cut words in 77 takes of narration.wav
- monotony: DONE (6 s): voice/body.wav sha256 0e25d254dc836eace2291a565bfeef9187ad8919511857aadfa2127f34518886: 2027-01-02_monotony_body.md: Result: FLAT
- listen_hook: DONE (15 s): voice/hook_mix.wav sha256 48896e34c2a0c579e9df9c1102f6903c1a3745e15b6a0bad7174a021a874a3e2: 2027-01-02_listen_hook.md: Listen-back check: 1 of 5 sentences to listen to (worst first)
- listen_hook_close: DONE (60 s): voice/hook_mix.wav sha256 48896e34c2a0c579e9df9c1102f6903c1a3745e15b6a0bad7174a021a874a3e2: 2027-01-02_listen_hook_close.md: Close listen (medium.en): 0 of 5 date / name sentences not heard in their spoken form
