# Sound checks in the cloud: commit 9e788670abfa, run credocableel-check-20270101T164652-0655ec, 14.9 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: DONE (836 s): voice/narration.wav sha256 8663c9c2c703fd1e7860529a1e3f12ad111c8be0365c7d26dd80849e5a688424: 2027-01-01_v6_quotes_joins.md: quotes: 2 of 12 under 1.00; joins: 15 of 76 under 1.00
- listen_close: DONE (528 s): voice/body.wav sha256 c6f6a3383a8a6fb90c8f9e993f060f0c7fa63306f3d837a191508fea21681017: 2027-01-01_listen_close.md: Close listen (medium.en): 1 of 30 date / name sentences not heard in their spoken form
- listen_body: DONE (298 s): voice/body.wav sha256 c6f6a3383a8a6fb90c8f9e993f060f0c7fa63306f3d837a191508fea21681017: 2027-01-01_listen_body.md: Listen-back check: 38 of 166 sentences to listen to (worst first)
- scrap_check: DONE (100 s): voice/narration.wav sha256 8663c9c2c703fd1e7860529a1e3f12ad111c8be0365c7d26dd80849e5a688424: 2027-01-01_v6_scrap_check.md: SCRAP CHECK: PASS: 0 scraps or cut words in 77 takes of narration.wav
- monotony: DONE (5 s): voice/body.wav sha256 c6f6a3383a8a6fb90c8f9e993f060f0c7fa63306f3d837a191508fea21681017: 2027-01-01_monotony_body.md: Result: FLAT
- listen_hook: DONE (14 s): voice/hook_mix.wav sha256 d8811856ff0df7d8533c4c5930b42db6b543ed73605edc2e00808ff8f8f18147: 2027-01-01_listen_hook.md: Listen-back check: 1 of 7 sentences to listen to (worst first)
- listen_hook_close: DONE (12 s): voice/hook_mix.wav sha256 d8811856ff0df7d8533c4c5930b42db6b543ed73605edc2e00808ff8f8f18147: 2027-01-01_listen_hook_close.md: Close listen (medium.en): 0 of 1 date / name sentences not heard in their spoken form
