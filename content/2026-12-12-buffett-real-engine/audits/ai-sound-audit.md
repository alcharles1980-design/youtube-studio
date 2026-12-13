# Does it sound AI-made? Audit of the pilot (12 Dec 2026)

## YouTube's rules (checked 12 Dec 2026)
- July 2026 clarification of the "inauthentic content" monetisation policy: three non-monetisable groups:
  generic/repetitive/template content; unsatisfying or off-putting content; AI personas presenting as a human expert
  giving advice on sensitive topics (finance named). Judged at channel level; "original insights or perspective" is the defence.
- Disclosure (YouTube Help 14328491): needed for realistic altered content (real people, real events, realistic scenes).
  Not needed for non-realistic animation, AI-written scripts, thumbnails, infographics, or cloning your own voice.
- What this means for us:
  1. The Analyst is a cartoon, never presented as a human expert; no advice; "Educational only. Not investment advice." stays.
  2. Each video needs the channel's own analysis ("our arithmetic", "our view") and must not follow one fixed template
     across uploads: vary structure, scene types and openings from video to video.
  3. Add to every description: "Narrated with a synthetic voice. Research, script and editing by Capital Unwrapped."
     (good faith; not legally required for our style).

## Script (tool: pipeline/qa/ai_tells.py)
Removed from draft 2: "But here's what most people miss", "That's the real trick", "Picture a...", "Imagine...",
"Fast forward to", "in plain words", "Keep that in mind as we go", "it's the big one", "Not quite.", "Both can be true",
"cuts both ways", "when it hurt", two rule-of-three lists, and the triple recap ending.
Added the channel's own perspective: "By our arithmetic, ~17% a year for 58 years" (176B / 20M over 1967-2025),
"We don't think so" (on 'just a formula'), "Our view: the paper undersells the hard part".
Rhythm: 191 sentences, mean 12.5 words, sd 6.9; same-length runs cut from 8 to 2.

## Voice
Kokoro (current) is clear but even: same pause after every sentence, same speed, no breath or room sound.
Samples (research/voice-test/2026-12-12-naturalness/, one labelled clip sent to Albert):
- A: current Kokoro Fenrir 0.9.
- B: Kokoro with varied pauses and speed per line, room tone, EQ, compression, loudness -16 LUFS.
- C: Chatterbox (MIT, commercial use OK) default voice, on a rented T4 GPU.
- D: Chatterbox shaped on our Fenrir voice. E: same, more expressive.
All five transcribe word-perfect except Chatterbox says "GE-ico": fix with a respelling if chosen.
Full video on Chatterbox: ~30-40 min of T4 at $0.40/h, about $0.30.
Strongest option not yet tested: Albert's own voice cloned from a 30-60 s phone recording (YouTube treats a
clone of your own voice as needing no disclosure, and it is unique to the channel).

## Visuals
Fixed 15 backgrounds with AI tells: garbled fake lettering (stall sign, newspapers, map, newsroom boards),
half-empty frames (cliff, coins box, engine, calendar, vault, desk), a 1960s-style train and a modern
monitor in 1951 scenes, a grey engine room off the palette. Remaining minor: a small framed sign in office_1951.
