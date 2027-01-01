# Sound checks in the cloud: commit 036aaf2b5ad0, run credocableel-check-20270101T055431-68e010, 1.4 job minutes
DONE = it ran and its report is saved (read its flags); FOUND = it ran and found faults; NOT RUN = nothing was checked, never a pass.

- quotes_joins: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- listen_close: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_body: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- scrap_check: NOT RUN (0 s): voice/narration.wav sha256 None: media.json records no sha256 for voice/narration.wav
- monotony: NOT RUN (0 s): voice/body.wav sha256 None: media.json records no sha256 for voice/body.wav
- listen_hook: DONE (32 s): voice/hook_mix.wav sha256 3059008c9e89b5f100158cde2638277365d06d0435b7b4f8fec3c61715b5c965: 2027-01-01_listen_hook.md: Listen-back check: 2 of 6 sentences to listen to (worst first)
- listen_hook_close: DONE (13 s): voice/hook_mix.wav sha256 3059008c9e89b5f100158cde2638277365d06d0435b7b4f8fec3c61715b5c965: 2027-01-01_listen_hook_close.md: Close listen (medium.en): 0 of 1 date / name sentences not heard in their spoken form
