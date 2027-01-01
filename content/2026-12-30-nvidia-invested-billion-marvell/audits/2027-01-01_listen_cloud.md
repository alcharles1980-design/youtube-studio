# Sound checks in the cloud: commit efae54a3c844, run nvidiainvest-check-20270101T071923-b31388, 1.4 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- listen_close: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_body: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- scrap_check: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- monotony: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_hook: DONE (33 s): voice/hook_mix.wav sha256 515ecc88d93250e00d9120dff04b934494c3eee6181620b083b0f9e5e1e2d211: 2027-01-01_listen_hook.md: Listen-back check: 0 of 9 sentences to listen to (worst first)
- listen_hook_close: DONE (33 s): voice/hook_mix.wav sha256 515ecc88d93250e00d9120dff04b934494c3eee6181620b083b0f9e5e1e2d211: 2027-01-01_listen_hook_close.md: Close listen (medium.en): 0 of 3 date / name sentences not heard in their spoken form
