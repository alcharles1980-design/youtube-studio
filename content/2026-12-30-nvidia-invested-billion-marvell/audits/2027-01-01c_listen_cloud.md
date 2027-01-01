# Sound checks in the cloud: commit c572ae69cd2e, run nvidiainvest-check-20270101T182001-d06e0c, 6.8 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: NOT RUN (0 s): voice/narration.wav sha256 ce0f3f1c732adca7b97b3676f7e489c70dac304c51365af686b13dd0fb3e6ed0: voice/v6_direction.json is not there, so the quotes are not known
- listen_close: DONE (344 s): voice/body.wav sha256 ad64c999cea9e3989fd20ec382abbfa81343a3ee0cb00c300e7ca7d9537f9a00: 2027-01-01b_listen_close.md: Close listen (medium.en): 4 of 22 date / name sentences not heard in their spoken form
- listen_body: DONE (331 s): voice/body.wav sha256 ad64c999cea9e3989fd20ec382abbfa81343a3ee0cb00c300e7ca7d9537f9a00: 2027-01-01b_listen_body.md: Listen-back check: 50 of 174 sentences to listen to (worst first)
- scrap_check: DONE (114 s): voice/narration.wav sha256 ce0f3f1c732adca7b97b3676f7e489c70dac304c51365af686b13dd0fb3e6ed0: 2027-01-01_v6_scrap_check.md: SCRAP CHECK: PASS: 0 scraps or cut words in 80 takes of narration.wav
- monotony: DONE (6 s): voice/body.wav sha256 ad64c999cea9e3989fd20ec382abbfa81343a3ee0cb00c300e7ca7d9537f9a00: 2027-01-01c_monotony_body.md: Result: FLAT
- listen_hook: DONE (47 s): voice/hook_mix.wav sha256 5b5b7646a86c3a03f953d921992cfd8edcfc1a9b49127a3120ed48efacb22175: 2027-01-01_listen_hook.md: Listen-back check: 1 of 9 sentences to listen to (worst first)
- listen_hook_close: DONE (136 s): voice/hook_mix.wav sha256 5b5b7646a86c3a03f953d921992cfd8edcfc1a9b49127a3120ed48efacb22175: 2027-01-01c_listen_hook_close.md: Close listen (medium.en): 0 of 3 date / name sentences not heard in their spoken form
