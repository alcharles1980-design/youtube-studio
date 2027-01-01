# Sound checks in the cloud: commit 376433e47d9c, run nvidiainvest-check-20270101T113717-aab0b5, 2.4 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- listen_close: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_body: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- scrap_check: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- monotony: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_hook: DONE (36 s): voice/hook_mix.wav sha256 5b5b7646a86c3a03f953d921992cfd8edcfc1a9b49127a3120ed48efacb22175: 2027-01-01_listen_hook.md: Listen-back check: 1 of 9 sentences to listen to (worst first)
- listen_hook_close: DONE (91 s): voice/hook_mix.wav sha256 5b5b7646a86c3a03f953d921992cfd8edcfc1a9b49127a3120ed48efacb22175: 2027-01-01_listen_hook_close.md: Close listen (medium.en): 0 of 3 date / name sentences not heard in their spoken form
