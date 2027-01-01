# Sound checks in the cloud: commit aaafb8182530, run credocableel-check-20270101T060555-2fd957, 1.8 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- listen_close: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_body: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- scrap_check: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- monotony: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_hook: DONE (37 s): voice/hook_mix.wav sha256 cd981b6d4dff955f526876282eb51bdb371b43e40ccb45226f46f542b680c2b3: 2027-01-01_listen_hook.md: Listen-back check: 2 of 6 sentences to listen to (worst first)
- listen_hook_close: DONE (15 s): voice/hook_mix.wav sha256 cd981b6d4dff955f526876282eb51bdb371b43e40ccb45226f46f542b680c2b3: 2027-01-01_listen_hook_close.md: Close listen (medium.en): 0 of 1 date / name sentences not heard in their spoken form
