# Sound checks in the cloud: commit b66098ef0bab, run nvidiainvest-check-20270101T110735-800e81, 2.0 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- listen_close: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_body: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- scrap_check: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- monotony: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_hook: DONE (36 s): voice/hook_mix.wav sha256 64ac08adefd25fd4e53ae41f4866347494633d2781c8a71b763b5f309f7672dd: 2027-01-01_listen_hook.md: Listen-back check: 0 of 9 sentences to listen to (worst first)
- listen_hook_close: DONE (68 s): voice/hook_mix.wav sha256 64ac08adefd25fd4e53ae41f4866347494633d2781c8a71b763b5f309f7672dd: 2027-01-01_listen_hook_close.md: Close listen (medium.en): 0 of 3 date / name sentences not heard in their spoken form
