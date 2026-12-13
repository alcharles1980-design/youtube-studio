# DECISIONS.md — dated decisions (who, what, why)

| Date | Project | Decision | Why | Decided by |
|---|---|---|---|---|
| 2026-12-09 | all | Keep the structure in its own template repo (agent-team-template); perfect it there, then pilot on one repo | One source of truth; test before rollout | Albert |
| 2026-12-09 | all | Adopt the agent-team structure (.claude agents, hooks, playbooks, sessions) | One shared way of working across projects and parallel chats | Albert |
| 2026-12-11 | youtube-studio | Build the channel business in its own private repo, youtube-studio, made from agent-team-template | One shared way of working; keeps channel work apart from the lab | Albert |
| 2026-12-11 | youtube-studio | Niche-neutral pipeline first; niche decided later from research | Albert: "decide later" | Albert |
| 2026-12-11 | youtube-studio | Everything is generated inside Claude (script, visuals, voice, edit, packaging) | Albert's requirement (9 Dec 2026) | Albert |
| 2026-12-11 | youtube-studio | Use youtube-agent-skill (MIT) as the script/packaging layer, copied into the repo with its licence | Tested and working; free | Albert ("install it") |
| 2026-12-11 | youtube-studio | Kie.ai over Replicate for closed video models | Same models, roughly half the price | Albert ("find cheaper platforms") |
| 2026-12-11 | youtube-studio | Claude merges its own pull requests itself, without asking | Albert: "go ahead and do it yourself without asking me" | Albert |
| 2026-12-12 | youtube-studio | Niche: markets, companies, finance and investing explained | Most-watched finance sub-niches; easiest for new channels; fits the quant lab's data (research/2026-12-12_niche-crosscheck.md) | Albert |
| 2026-12-12 | youtube-studio | Content mix ~40% companies/famous investors, ~40% markets and investing explained, ~20% economy news; 12-16 min, 2-3 a week | Demand and pay by sub-niche; leaders in the niche publish fewer, better videos | Albert |
| 2026-12-12 | youtube-studio | Channel name: Capital Unwrapped (@CapitalUnwrapped, capitalunwrapped.com) | Chosen from 4 rounds (~300 names checked); handle and .com free, no same-name channel | Albert |
| 2026-12-12 | youtube-studio | Look: direction C "Paper Edition" (newsprint, ink, press red, serif masthead) is the base; add an original recurring character; test narrow-caps thumbnail words | Albert liked C; style survey of top 25 | Albert |
| 2026-12-12 | youtube-studio | Look picks: character The Analyst; thumbnails in heavy narrow caps (Anton); logo narrow caps with a red "CU" circle icon | Chosen from the canvas options | Albert |
| 2026-12-12 | youtube-studio | Character: The Analyst version D (curly hair, round glasses, red sweater, no tie) | Picked from six versions on the design options canvas | Albert |
| 2026-12-12 | youtube-studio | Character LOCKED: The Analyst D1 with 15 numbered faces (channel/character/) | Albert approved D1 and the 15-face sheet | Albert |
| 2026-12-12 | youtube-studio | Brand picks: thumbnail layout 6 (highlighter bar), logo 3 (label block), icon B (ink CU), banner C (red band, tagline "How money really works") | Picked from the design options canvas; supersedes the stacked-caps logo and red CU icon | Albert |
| 2026-12-12 | youtube-studio | Voice: Kokoro am_fenrir (free) | Picked from eight Kokoro voices; ElevenLabs costs ~$3-4 a long video ($99 Pro at 2-3 a week) | Albert |
| 2026-12-12 | youtube-studio | Video rules R1-R9 in channel/RULES.md are mandatory for every long video (checklist section added) | Gemini watched the top proof videos; pace, hook timing, accuracy and mechanism gaps found | Albert |

- 2026-12-12: Channel voice = Chatterbox "voice D" (shaped on our Kokoro Fenrir clip; MIT; ~$0.20 a video on a T4). Kokoro Fenrir 0.9 = fallback. Reason: Kokoro's even pacing sounds machine-made (Albert's AI-sound audit). Pipeline: pipeline/voice/.
- 2026-12-12: Every script passes pipeline/qa/ai_tells.py and contains the channel's own analysis ('our arithmetic', 'our view'); descriptions carry 'Narrated with a synthetic voice; research and editing by Capital Unwrapped.'
- 2026-12-12: Rule R10 (Albert): narration must sound like a person talking: no headline fragments, lists read as one-line sentences, or announcer cues; headlines go on screen. ai_tells.py flags them. Numbers spoken naturally ("a hundred and seventy-six billion", "the same hundred dollars", "a dollar seventy") via pipeline/voice/prep_lines.py.
- 2026-12-12: Rule R11 (Albert): every script is checked against channel/SCRIPT_FLAWS.md (known flaws with real examples) and cold-reviewed by a fresh-context agent (pipeline/qa/cold_review_prompt.md) before voicing; every new flaw found is added to the list in the same session. ai_tells.py now also flags filler/labels, the same opener twice running and unusual words repeated nearby.
- 2026-12-12: Rule R12 (Albert): after every script change, every on-screen word is checked against its sentence, and check stills of every scene are reviewed against SCRIPT_FLAWS.md section E and by a fresh-context agent (pipeline/qa/visual_review_prompt.md) before the full render. SCRIPT_FLAWS.md gains P8-P16 and the picture review steps.
- 2026-12-12: Float chart (P45) to be rebuilt as a linear bar chart growing bar by bar, in the same re-render (Albert).
- 2026-12-13: Rule R13 (Albert): every video is punchy but flows. Chatterbox at exaggeration 0.65 / cfg 0.35, four takes a line picked together (pipeline/voice/pick_takes.py), hook gaps by meaning (voice/hook_gaps.json), speed-up at most 4%, listen_check compares numbers, key-word punches (hook_punch.json) and sparse code-made effects (pipeline/audio/sfx.py); opening tested on its own first; opening pace 25+ changes a minute. No music for now. Skill capital-unwrapped-brand 1.6.0.
- 2026-12-13: channel/QUALITY_STANDARD.md (Albert): everything learned on the pilot is the minimum standard for every video and every piece of content; gates in order; linked from AGENTS.md, .claude/CLAUDE.md, CHANNEL.md, content READMEs, STATE.md, the reviewer agent, the handoff bundle and the brand skill (1.7.0).
