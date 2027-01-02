# Sound checks in the cloud: commit 64280a7a4ccb, run anthropic-check-20270102T061554-3c5ccf, 14.8 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: NOT RUN (0 s): voice/narration.wav sha256 c8bf1a7a28906f31a0b4400b4786b68ce97e71ed42426f3a11ae2ebe405882ff: voice/v5_direction.json is not there, so the quotes are not known
- listen_close: DONE (798 s): voice/body.wav sha256 95289aa45a93cd7b2be26221a95c4b27f7616464f3487c6565a362216be91f4b: 2027-01-02_listen_close.md: Close listen (medium.en): 5 of 53 date / name sentences not heard in their spoken form
- listen_body: DONE (408 s): voice/body.wav sha256 95289aa45a93cd7b2be26221a95c4b27f7616464f3487c6565a362216be91f4b: 2027-01-02_listen_body.md: Listen-back check: 65 of 186 sentences to listen to (worst first)
- scrap_check: DONE (175 s): voice/narration.wav sha256 c8bf1a7a28906f31a0b4400b4786b68ce97e71ed42426f3a11ae2ebe405882ff: 2027-01-02_v5_scrap_check.md: SCRAP CHECK: PASS: 0 scraps or cut words in 89 takes of narration.wav
- monotony: DONE (9 s): voice/body.wav sha256 95289aa45a93cd7b2be26221a95c4b27f7616464f3487c6565a362216be91f4b: 2027-01-02_monotony_body.md: Result: FLAT
- listen_hook: DONE (69 s): voice/hook_mix.wav sha256 f0d4f431baa77ad54f618d59a7fb6f13350a1633e0fdaff0e78ee10637030752: 2027-01-02_listen_hook.md: Listen-back check: 3 of 13 sentences to listen to (worst first)
- listen_hook_close: DONE (61 s): voice/hook_mix.wav sha256 f0d4f431baa77ad54f618d59a7fb6f13350a1633e0fdaff0e78ee10637030752: 2027-01-02_listen_hook_close.md: Close listen (medium.en): 1 of 4 date / name sentences not heard in their spoken form
