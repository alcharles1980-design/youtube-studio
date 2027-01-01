# Sound checks in the cloud: commit 454310817c23, run nvidiainvest-check-20270101T160136-ba417d, 18.2 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: DONE (1029 s): voice/narration.wav sha256 c641a039b70d485461c3af28df96c36cde82cbc7f094d909bbe2e426bda244fb: 2027-01-01_v5_quotes_joins.md: quotes: 6 of 21 under 1.00; joins: 49 of 79 under 1.00
- listen_close: DONE (234 s): voice/body.wav sha256 5d0c4e98109f75d7c45d8c9b4d68bd0519319b861612e9c2df7786e689e90b5d: 2027-01-01_listen_close.md: Close listen (medium.en): 2 of 22 date / name sentences not heard in their spoken form
- listen_body: DONE (329 s): voice/body.wav sha256 5d0c4e98109f75d7c45d8c9b4d68bd0519319b861612e9c2df7786e689e90b5d: 2027-01-01_listen_body.md: Listen-back check: 56 of 174 sentences to listen to (worst first)
- scrap_check: DONE (130 s): voice/narration.wav sha256 c641a039b70d485461c3af28df96c36cde82cbc7f094d909bbe2e426bda244fb: 2027-01-01_v5_scrap_check.md: SCRAP CHECK: PASS: 0 scraps or cut words in 80 takes of narration.wav
- monotony: DONE (6 s): voice/body.wav sha256 5d0c4e98109f75d7c45d8c9b4d68bd0519319b861612e9c2df7786e689e90b5d: 2027-01-01_monotony_body.md: Result: FLAT
- listen_hook: DONE (27 s): voice/hook_mix.wav sha256 5b5b7646a86c3a03f953d921992cfd8edcfc1a9b49127a3120ed48efacb22175: 2027-01-01_listen_hook.md: Listen-back check: 1 of 9 sentences to listen to (worst first)
- listen_hook_close: DONE (124 s): voice/hook_mix.wav sha256 5b5b7646a86c3a03f953d921992cfd8edcfc1a9b49127a3120ed48efacb22175: 2027-01-01b_listen_hook_close.md: Close listen (medium.en): 0 of 3 date / name sentences not heard in their spoken form
