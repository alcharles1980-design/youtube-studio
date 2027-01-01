Verdict: PASS

Area: voice
Reviewed commit: f06167c2ec4db529e48c06f396a1db442dcdffad
Branch: ops/voice-sharp, round 2 (round 1 was 4725240c). READY FOR REVIEW was on record for this commit.
REAL findings: 0

| id | label | where | finding | fix |
|---|---|---|---|---|
| v1-1 | CLOSED | `scripts/preview.py` film_sample | Run again with filming stubbed and the real sound mux. Level at 2-4 kHz against 300-1000 Hz: raw -12.6 dB, preview sample -6.7 dB, the same as the film. An exempt film's preview stays raw (-12.6). | None. |
| v1-2 | CLOSED | `voice_sound.finish` | render_tail.finish run seven times (draft path). Same inputs, or only the raw file's time changed: all three outputs kept. Another tone, another hook, or a damaged finished file: sound and film made again, pictures kept. | None. |
| v2-1 | safe-but-noted | `voice_sound.finish` temp names; `chunks.py:199` | A render killed in the middle leaves its temp file for good. Names now carry the process id, so the next run does not overwrite them, and media_safe.sweep is called on the cache and WORK only, not WORK/voice_sound. Run: kill -9 during a 15-minute narration left body.13652.tone.part.wav, 168 MB. | Call `media_safe.sweep(out.parent)` at the start of finish(). The names already fit it. |
| v2-2 | safe-but-noted | `directed.py:682` | The first-chapter sample calls finish() directly, so it gets the new sound even for the three exempt films, whose film would stay raw. It matters only if one of them is voiced again. By reading. | Use the film's folder to decide, as sound() does, or take a film off RAW when it is voiced again. |
| v2-3 | safe-but-noted | `voice_check.write_record` on the cloud path | render_video imports voice_sound only when it writes the record, after the cloud job ends. If TONE were changed in that folder during the wait, the record would name the new sound for a film made with the old one. Very unlikely. By reading. | Import voice_sound at the start of a cloud render, or take the setting from the job's result. |
| v2-4 | cosmetic | `pipeline/voice/README.md:160` | Still says `chapter.wav` is "his sample to hear"; it is now chapter_film.wav. | Name chapter_film.wav there. |

## Other round 1 items
- **v1-3** fixed in the code (read; the test checks the line). v2-4 is its leftover.
- **v1-4** fixed, run through pre_albert.py --render with a stand-in film:

| film | record with today's setting, written the cloud way (sha256 given) | record without the field | record with another number |
|---|---|---|---|
| SpaceX (exempt) | passes, field "raw" | passes | stopped |
| Anthropic (new) | passes | stopped | stopped |

- **v1-5, v1-6** wording is right. **v1-7** fixed: two processes on one output at once both finished, -16.2 LUFS. **v1-9** fixed: all three exempt names, the de-esser and the muffled-voice flaw in SCRIPT_FLAWS are in the test, and the rule line now names it.
- **v1-8** was left as it is, as round 1 allowed.

## What the fixes could have broken
- **sys.path additions:** no module name in pipeline/render/engine is also used in scripts, pipeline/qa, pipeline/voice, pipeline/render, pipeline/render/scene or pipeline/imagery, so nothing is hidden by the new order.
- **Film keys:** voice_sound.py is in no chunk or hook film key, so pictures are not filmed again for a sound change.
- **Tests run here, all pass:** voice_sound, pipeline_round2, heavy_wiring, cloud_tail, first_chapter, pre_albert (3 min 43 s), speedup_preview.

## Not run
The full suite (on the cloud), a real cloud tail job, a full opening render. pre_albert on the real Anthropic opening-test.mp4 gave no result before its time limit; the same case, a record without the field, was stopped with the stand-in film.
