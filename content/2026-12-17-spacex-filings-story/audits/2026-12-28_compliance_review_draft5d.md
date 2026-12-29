Script sha: 2f8a3a0bb954
Claims sha: 5049c0cf0ffa
Revision: 38b52769
Claims blob: 69965f0e1cdbecbd717812407db5dea8823c4113
Spoken sha: 506539708c38
Screen sha: d3a0d730b447
Scope: full

Verdict: FIX FIRST

**Fix first.** One package fix, no new render. The film is publishable as cut. I judged stills from the finished film, not motion or sound.

## Answers
1. **Advice: PASS.** Nothing says buy, sell or hold, and no return is promised. The lock-up passage says only what Musk may do from 12 June 2027 (424B4). The education-only line is spoken and shown just before the closing question.
2. **No AI expert: PASS.** The channel speaks ("our arithmetic", "on our reading").
3. **Original value: PASS.** It adds a dated answer to "who paid at each step", with our own sums on building against cash coming in, by business. It reads as analysis, not a template or a copy.
4. **People: PASS, see 2.** No accusing word is used about anyone. Musk's voting control and the dependence risk carry the prospectus as source. The Shotwell and Musk quotes match the ledger. Portraits are head and shoulders, visibly painted and labelled. No private person is named, and the unnamed customer stays unnamed.
5. **Title, thumbnails, tags, comment: finding 1.** Pair 1 is fair: "profit engine" with a dish is Starlink, which the film supports. Pair 2 misleads. The tags are on topic, the pinned comment gives no advice, and nothing is aimed at children.
6. **Advertisers: PASS.** I would answer "none" on every line. The 2006 failure (from 0:14) is shown as smoke over an island, with no people or injury. Starshield shows no weapon.
7. **Copyright: PASS.** Quotes are short and attributed. No music is listed or declared. NASA photos are credited, with a no-endorsement line. SpaceX lettering appears only on hardware in NASA photos, not as an added logo. The generated cars in the frames I saw carry no badge.
8. **Disclosure: PASS, see 4 and 5.** The description names the synthetic voice, the AI pictures and the AI portraits. The altered-content answer is Yes, which is right for realistic scenes. "Copies no real person" is not claimed as fact. The audience is "not made for kids".
9. **Contested claims: PASS, see 3.** The film gives good news and risks, both from the filings, and takes no political side.

**Tool lines.** The safety check has 0 FAIL and 1 WARN (end card not measured). Stills of the ending show none; UPLOAD.md says so and gives a workable end-screen start. Not a policy problem.

## Findings
1. **REAL. Pair 2 in `metadata.json` `ab_test`: title B with thumbnail B.** "SpaceX Spent $19.6 Billion in 3 Months. Who Pays?" beside Musk's face and "MUSK'S AI BILL" reads as a $19.6 billion AI bill, and as Musk's. The $19.6 billion is all building by SpaceX. AI was $16.4 billion of it, 84% (c70 to c72), and the company pays. This is the fault recorded in PILOT_LESSONS 51: each part is defensible alone, the pair is not.
   **Fix, no render:** change title B, for example to "SpaceX Spent $19.6 Billion in 3 Months, Mostly on AI". Lint the new pair and update `metadata.json`, `UPLOAD.md` and `packaging.md`. Or drop pair 2 and publish with pair 1 alone.

2. **Safe-but-noted. Portraits of living people, above all on the thumbnails.** `channel/POLICY.md` D and RULES R6 still say "drawn in our ink style". Albert approved the painted Musk style and the Shotwell portraits, but RIGHTS rows 17 and 18 are marked as awaiting him, and the likeness-law question is open.
   **Fix:** put rows 17 and 18 in his approval 4 packet, so his yes covers portraits used to sell the video. Then date the exception in POLICY D.

3. **Safe-but-noted; needs a new version to say it in the film. I would still publish.** The film gives the 2025 net loss ($4.9 billion, p33) but never the third quarter's net income of $4.4 billion, a headline of the same release it uses (c58). It does give the nine-month operating profit, so nothing is false, but a critic could call it selective.
   **Fix:** add one description line now: "SpaceX also reported net income of $4.4 billion for the third quarter of 2026, helped by interest, other income and a tax benefit; the video uses operating profit to compare the three businesses." Say it in chapter 7 if the film is rendered again.

4. **Cosmetic. File path.** `UPLOAD.md` names "final/upload-1080p.mp4 on Hugging Face"; `media.json` lists `renders/full-v5-upload-1080p.mp4`. Older 1080p cuts sit in the same store.
   **Fix:** use the `media.json` path and its sha256.

5. **Cosmetic. `brief.md`, "Realistic AI footage?"** It says no, with `contains_synthetic_media` false and non-realistic illustrations. The film and `metadata.json` say the opposite.
   **Fix:** correct the line with a date, so nobody copies the old answer on upload day.

Findings: 5
REAL: 1

## Handoff
1. **Done:** compliance review of draft 5d; this file only.
2. **Checks run:** read the launcher's safety_check output (0 FAIL, 1 WARN, answered above); viewed both thumbnails, the four frame sheets and about 45 further stills from the finished film.
3. **Open doubts:** the likeness question (2). Outside this gate: `2026-12-28_pre_albert_render.md` reads FAIL on pace.
4. **For the next stage (packager):** fix 1, 4 and 5 and add the line in 3; no render needed. The showrunner puts 2 in the approval packet.
5. **Definition of done met:** yes; all nine questions answered.

Suggestion: have package_check.py print each A/B pair as one line (title + thumbnail words) and warn when one half has a dollar figure and the other names a person or a single business, so the pair is judged before this gate.
