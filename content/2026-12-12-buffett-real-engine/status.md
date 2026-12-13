# Status and checklist: The Real Engine Behind Warren Buffett's Fortune

**Now:** v5 watched by Albert (13 Dec 2026): eight notes, all logged as flaws with checks; script is draft 7 (the five wording notes and the Chapter 3 bridge applied; fact_diff clean). **Next (v6), on Albert's go:** voice the 7 changed lines (4 takes) and re-pick 8:01 'Risks' and 9:23 'railway company'; re-sync spec.py for P12, P14, P47, P51 (bridge line, clean chapter cut, a last-line change on P50) and give the 13:07-13:14 hold before chapter 5 a last-line step too (found by final_check.py on v5); render with `--chunks` from the seeded v5 cache, then gates 10b-10d; stills either side of every chapter break; render.
Tick a box only when the check has actually been run; write the date and what was found.

## 1. Idea and research
- [x] Topic chosen from search demand and trends (12 Dec 2026)
- [x] Top competing videos watched with Gemini; their gaps noted (research/video-notes/05-buffett_*)
- [ ] Patrick Boyle's "How Economists Finally Cracked Warren Buffett" watched (rule R4) - not yet done
- [x] Every number sourced and dated (script.md Sources); VERIFY items resolved (12 Dec)

## 2. Script (script.md)
- [x] Hook: biggest number first by 0:10, twist and question by ~0:35 (rule R2)
- [x] Fairness on contested claims: the paper's counterpoint and authors' AQR disclosure included (rule R5)
- [x] `python pipeline/qa/ai_tells.py script.md`: AI phrases removed, rhythm varied (12 Dec; audits/ai-sound-audit.md)
- [x] Channel's own perspective present ("our arithmetic", "our view") - YouTube inauthentic-content policy
- [x] No advice; ends with the education-only, not-investment-advice line
- [x] R10 natural speech: no headline fragments, lists or announcer cues in the narration (ai_tells.py "R10 FRAGMENTS" empty, 12 Dec)
- [x] Checked against channel/SCRIPT_FLAWS.md; cold review by a fresh agent saved (audits/2026-12-12_flow_review.md); 12 REAL findings fixed (12 Dec)
- [x] On-screen words match the script after edits; no overlay step lost (12 Dec)
- [x] Numbers spoken naturally ("a hundred and seventy-six billion", "a dollar seventy") - checked in voice/lines.json

## 3. Voice (voice/)
- [x] `python .claude/skills/capital-unwrapped-brand/scripts/say.py --check script.md` read-back list reviewed (years, names)
- [x] Voiced with Chatterbox voice D (pipeline/voice/README.md); 190 sentences
- [x] Listen-back check: audits/listen-check-chatterbox-*.md - only number formatting and name spellings flagged
- [x] Pauses vary by sentence / paragraph / chapter; mastered to -16 LUFS

## 4. Pictures (visuals/)
- [x] 48 backgrounds, Cloudflare FLUX.2 klein 4B with style references (visuals/background_prompts.py)
- [x] Background audit: no fake lettering, no empty halves, no wrong-era objects (15 redrawn 12 Dec)
- [ ] lobby_1951 still has two modern-looking monitors on the reception desk (~4:15) - fix on next render
- [x] Check stills looked at before the full render (`render_video.py --stills`)
- [x] Overlap check: no card or stamp hidden behind a headline or name card (10 fixed 12 Dec)
- [x] Captions, cards, chart labels and sources match the current script (12 Dec, after flow pass 2)
- [x] Named people drawn and labelled correctly: 1951 lobby and office redrawn (12 Dec)
- [x] Visual cold review saved (audits/2026-12-12_flow_review.md): REAL findings fixed; open cosmetic items listed there
- [x] Float chart rebuilt as a linear bar chart that grows bar by bar, timed to the spoken years, 2010 added (13 Dec)
- [x] At least 15 picture changes a minute (17.8)

## 5. Render
- [x] Rendered (pipeline/render/engine/render_video.py); final 15:40, 1920x1080, 30 fps
- [x] Watched in full by Claude at key points; sound in sync
- [ ] Watched in full by Albert

## 6. Package
- [x] Thumbnail (thumbnail/make_thumbnail.py), readable at phone size
- [x] Title, description (first two lines carry the search words), 8 chapters, 12 tags: metadata.json, UPLOAD.md
- [x] Description says the narration is a synthetic voice

## 7. Publish and learn
- [ ] Albert approved
- [ ] Uploaded (Education; not for kids; altered/synthetic: No) - video id:
- [ ] 7-day review (/yt-retention) - [ ] 28-day review

## Where the big files are
Hugging Face dataset `Greattests/youtube-studio-media` (private), folder `videos/2026-12-12-buffett-real-engine/`; list in media.json.

## Spend
~$0.40 (Cloudflare images ~$0.10; T4 GPU voice ~$0.25; Kie.ai tests $0.06). Logged in sessions/costs.csv.
