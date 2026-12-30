# Sound checks in the cloud: commit 42e1c909c3b4, run spacexfiling-check-20261230T055929-9b6e93, 17.4 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: DONE (979 s): voice/narration.wav sha256 9926c4527f58105dc9706b752ea653d52f1bff8482f6e0b94519f1a311c5b019: 2026-12-30_v7_quotes_joins.md: quotes: 0 of 11 under 1.00; joins: 5 of 86 under 1.00
- listen_close: DONE (938 s): voice/body.wav sha256 895c3f1906ec80ff9cee96685826cdc78ccd6eeb37cb7b46fd258703663ffc8c: 2026-12-30_listen_close.md: Close listen (medium.en): 3 of 81 date / name sentences not heard in their spoken form
- listen_body: DONE (281 s): voice/body.wav sha256 895c3f1906ec80ff9cee96685826cdc78ccd6eeb37cb7b46fd258703663ffc8c: 2026-12-30_listen_body.md: Listen-back check: 42 of 189 sentences to listen to (worst first)
- scrap_check: DONE (149 s): voice/narration.wav sha256 9926c4527f58105dc9706b752ea653d52f1bff8482f6e0b94519f1a311c5b019: 2026-12-30_v7_scrap_check.md: SCRAP CHECK: PASS: 0 scraps or cut words in 87 takes of narration.wav
- monotony: DONE (5 s): voice/body.wav sha256 895c3f1906ec80ff9cee96685826cdc78ccd6eeb37cb7b46fd258703663ffc8c: 2026-12-30_monotony_body.md: Result: FLAT
- listen_hook: DONE (14 s): voice/hook_mix.wav sha256 7b40c058b3df32bef6c2722a7bfed876e289978bd5f396070caa936ea18eb8c3: 2026-12-30_listen_hook.md: Listen-back check: 2 of 5 sentences to listen to (worst first)
- listen_hook_close: DONE (31 s): voice/hook_mix.wav sha256 7b40c058b3df32bef6c2722a7bfed876e289978bd5f396070caa936ea18eb8c3: 2026-12-30_listen_hook_close.md: Close listen (medium.en): 1 of 3 date / name sentences not heard in their spoken form
