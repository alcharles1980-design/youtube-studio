# Sound checks in the cloud: commit 86298525f682, run credocableel-check-20270101T182534-3f897f, 16.6 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: DONE (925 s): voice/narration.wav sha256 776e3a3568160c277538fbf4c2b2effce1e2dbd4b65980223f72100a2a369875: 2027-01-01_v8_quotes_joins.md: quotes: 2 of 12 under 1.00; joins: 15 of 76 under 1.00
- listen_close: DONE (417 s): voice/body.wav sha256 2bc270c374ec6c06644bc09cf5fc294e401c2f63537672893f820a7bfad48bd5: 2027-01-01b_listen_close.md: Close listen (medium.en): 2 of 30 date / name sentences not heard in their spoken form
- listen_body: DONE (323 s): voice/body.wav sha256 2bc270c374ec6c06644bc09cf5fc294e401c2f63537672893f820a7bfad48bd5: 2027-01-01b_listen_body.md: Listen-back check: 35 of 166 sentences to listen to (worst first)
- scrap_check: DONE (96 s): voice/narration.wav sha256 776e3a3568160c277538fbf4c2b2effce1e2dbd4b65980223f72100a2a369875: 2027-01-01_v8_scrap_check.md: SCRAP CHECK: PASS: 0 scraps or cut words in 77 takes of narration.wav
- monotony: DONE (5 s): voice/body.wav sha256 2bc270c374ec6c06644bc09cf5fc294e401c2f63537672893f820a7bfad48bd5: 2027-01-01b_monotony_body.md: Result: FLAT
- listen_hook: DONE (14 s): voice/hook_mix.wav sha256 d8811856ff0df7d8533c4c5930b42db6b543ed73605edc2e00808ff8f8f18147: 2027-01-01_listen_hook.md: Listen-back check: 1 of 7 sentences to listen to (worst first)
- listen_hook_close: DONE (12 s): voice/hook_mix.wav sha256 d8811856ff0df7d8533c4c5930b42db6b543ed73605edc2e00808ff8f8f18147: 2027-01-01_listen_hook_close.md: Close listen (medium.en): 0 of 1 date / name sentences not heard in their spoken form
