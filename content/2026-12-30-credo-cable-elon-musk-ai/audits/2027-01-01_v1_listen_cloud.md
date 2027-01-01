# Sound checks in the cloud: commit f95514a34e6e, run credocableel-check-20270101T051907-1b226e, 1.5 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- listen_close: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_body: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- scrap_check: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- monotony: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_hook: DONE (34 s): voice/hook_mix.wav sha256 88bae125c9772f2da6eb09b8db5f40aac957b7d72f3765345010fd76c728f305: 2027-01-01_listen_hook.md: Listen-back check: 1 of 6 sentences to listen to (worst first)
- listen_hook_close: DONE (14 s): voice/hook_mix.wav sha256 88bae125c9772f2da6eb09b8db5f40aac957b7d72f3765345010fd76c728f305: 2027-01-01_listen_hook_close.md: Close listen (medium.en): 0 of 1 date / name sentences not heard in their spoken form
