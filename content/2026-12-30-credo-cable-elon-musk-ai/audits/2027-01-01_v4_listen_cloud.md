# Sound checks in the cloud: commit 6bae90abf52e, run credocableel-check-20270101T110755-0726cb, 1.8 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- listen_close: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_body: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- scrap_check: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- monotony: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_hook: DONE (30 s): voice/hook_mix.wav sha256 b47babe995168446660ae8367c87368f0b398b5eb83e07d71cdbb2b66cb7b0ad: 2027-01-01_listen_hook.md: Listen-back check: 2 of 7 sentences to listen to (worst first)
- listen_hook_close: DONE (12 s): voice/hook_mix.wav sha256 b47babe995168446660ae8367c87368f0b398b5eb83e07d71cdbb2b66cb7b0ad: 2027-01-01_listen_hook_close.md: Close listen (medium.en): 0 of 1 date / name sentences not heard in their spoken form
