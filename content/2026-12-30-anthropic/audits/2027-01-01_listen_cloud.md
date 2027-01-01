# Sound checks in the cloud: commit e29d388b27c9, run anthropic-check-20270101T112416-13b0f5, 1.5 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- listen_close: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_body: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- scrap_check: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- monotony: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_hook: DONE (38 s): voice/hook_mix.wav sha256 f3377ebaa06d8ce9db1e155594281e4d84923235a13d320b6c9e5ec1a5c626a3: 2027-01-01_listen_hook.md: Listen-back check: 4 of 11 sentences to listen to (worst first)
- listen_hook_close: DONE (38 s): voice/hook_mix.wav sha256 f3377ebaa06d8ce9db1e155594281e4d84923235a13d320b6c9e5ec1a5c626a3: 2027-01-01_listen_hook_close.md: Close listen (medium.en): 1 of 4 date / name sentences not heard in their spoken form
