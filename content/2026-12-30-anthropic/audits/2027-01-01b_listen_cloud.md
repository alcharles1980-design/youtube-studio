# Sound checks in the cloud: commit ad82c3a8fc49, run anthropic-check-20270101T223229-bcdec3, 1.7 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- listen_close: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_body: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- scrap_check: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- monotony: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_hook: DONE (50 s): voice/hook_mix.wav sha256 f0d4f431baa77ad54f618d59a7fb6f13350a1633e0fdaff0e78ee10637030752: 2027-01-01b_listen_hook.md: Listen-back check: 3 of 13 sentences to listen to (worst first)
- listen_hook_close: DONE (42 s): voice/hook_mix.wav sha256 f0d4f431baa77ad54f618d59a7fb6f13350a1633e0fdaff0e78ee10637030752: 2027-01-01b_listen_hook_close.md: Close listen (medium.en): 1 of 4 date / name sentences not heard in their spoken form
