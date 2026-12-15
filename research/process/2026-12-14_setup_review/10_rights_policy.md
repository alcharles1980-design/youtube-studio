# Reviewer 10 of 11: rights, licences and platform policy

Repo `/home/claude/youtube-studio`, branch `process/setup-review`, commit `16f6db0`, read on 14 Dec 2026.
Read-only: no tracked file changed, no commit, no branch switch. Paths below are relative to the repo root. Where a
section is about one video, a short path such as `script.md`, `claims.yaml`, `visuals/...` or `audits/...` is inside
that video's folder: `content/2026-12-14-nvidia-jensen-huang/`, or `content/2026-12-12-buffett-real-engine/` where the
pilot is named.

I am not a lawyer. I flag and ask; I do not rule. Every licence or platform rule quoted here is the repo's own wording
(with file and line) or a licence file I opened in this workspace. I state none from memory, and I read no web page.
Where the repo has nothing I write "not recorded" and say what to look up and where.

## Verdict

The care taken with content is high. I found no sentence in either script that says more about a person than the saved
source says, and the NVIDIA chapter on November 2026 is built on three saved filings whose words I could match one by
one. The weak side is the paper trail for rights. Of the 16 rows in the register below, one has its licence text saved
in the repo (the third-party YouTube skills) and two more have a day on which a page was read (public data from the SEC
and FRED, with links; the image model, without one). The rest rest on a one-line claim or on nothing.

Three gaps touch every video or the whole brand and should have a written answer before the first upload:
1. **The voice.** It is shaped on a clip of a third party's preset voice (Kokoro "am_fenrir"). The repo records no
   licence for Kokoro, no origin for that voice and no saved proof of the Chatterbox licence. Yet the upload sheet gives
   YouTube, as a fact, that the voice "copies no real person".
2. **Accusations.** The automatic check prints PASS on the NVIDIA script. It does not see chapter 7 at all. The
   "sensitive" mark on that chapter's 22 ledger rows is read by no tool. The stale date is a real test, but a one-time one.
3. **The name.** "Capital Unwrapped" has never had a trade mark search (the repo says "not checked: trademarks").

After those: one picture in the pilot's opening was made by a different service from the one recorded; the NVIDIA
wordmark came from Wikimedia Commons with no licence note and no brand rules read; nobody at the safety gate looks at
the pictures inside a video. None of this needs a rebuild. Most of it is a look-up, a saved copy and a line in a
register. **Rights verdict: not yet clear to publish; clear once findings F1 to F10 each have an answer written down.**

## 1. The asset-rights register

"Commercial use" means use on a channel that earns money. "By statement" means the repo says so with no saved proof.

| # | Asset | What it is and where it comes from | Licence or terms as the repo records them | Commercial use recorded as allowed? | Where the evidence is saved | What is missing |
|---|---|---|---|---|---|---|
| 1 | Voice engine | Chatterbox text-to-speech: package `chatterbox-tts==0.1.7`, weights `ResembleAI/chatterbox` at revision `5bb1f6ee58e5` (`pipeline/voice/job_full.py:5-7`), run on a rented GPU. Its maker has archived it (`pipeline/voice/README.md:46-47`) | "Chatterbox (Resemble AI, MIT licence, commercial use OK)" (`pipeline/voice/README.md:2-3`); "The licence is MIT, so we may keep using it" (`:48`); "free (MIT)" (`integrations/REGISTRY.md:19`) | Yes, by statement | Nowhere. No licence file, no link to the licence, no date it was read. (The links at `research/2026-12-13_agents-and-tools.md:37-38` are for "archived", not for the licence) | The licence text for version 0.1.7. Whether it also covers the weights at that revision (the model card). Any condition on shaping a voice from a clip. Our own copy of the weights (`README.md:60`, Albert's call) |
| 2 | Reference clip the voice is shaped on | `pipeline/voice/fenrir_ref.wav`: 12.0 s, 24 kHz, mono (measured). "this clip is the channel's voice" (`pipeline/voice/README.md:3`). In git since commit `64d5601` (13 Dec 2026); copies on Hugging Face | Not recorded. The repo calls it "our own Kokoro am_fenrir clip" (`README.md:3`) | Not recorded | The file only | When and how it was made (text, speed, model files, command). Its checksum (I measured sha256 `1e70a55d152f3b06795ebc9fb4254e944f740ed6b70f34c55a80c19f13350a48`). Kokoro's terms for what its voices produce. Where Kokoro's "am_fenrir" voice itself comes from |
| 3 | Fallback voice | Kokoro v1.0 through `kokoro-onnx`, voice `am_fenrir`, speed 0.9. Model files download from a GitHub release (`.claude/skills/capital-unwrapped-brand/scripts/voice.py:12-23`) | "Kokoro v1.0 (free, open source)" (`voice.py:1`; `research/voice-test/README.md:3`). No licence is named | Not recorded | Nowhere | The licence of the model, of the voices file and of `kokoro-onnx`; checksums of the two files |
| 4 | Image model and its host | FLUX.2 klein 4B on Cloudflare Workers AI through our own worker `cu-imagegen` (`pipeline/cf_image.py:5-6`) | "Licence: Apache 2.0, commercial use allowed (model card on Hugging Face, read 14 Dec 2026). The 9B model is non-commercial: never use `klein9` for a published picture." (`integrations/others.md:24`) | Yes for the model weights, by statement with a read date | A read date. No link, no copy | The host's terms for use of the pictures. Any rule of the model's maker on pictures of real, named people. A guard in code (F15) |
| 5 | Other picture makers actually used | Kie.ai "nano-banana" and other early tests of 12 Dec 2026 (`research/image-models/compare.jpg`). One such picture is in the pilot's opening (F5) | Not recorded (`integrations/kie.md` has no terms line) | Not recorded | Nowhere | Kie.ai's terms and the model's terms. The maker of six early pictures (`content/2026-12-12-buffett-real-engine/visuals/background_prompts.py:3-5`, `:68-75`) |
| 6 | Fonts | Anton (headlines, logo, thumbnails) and Inter (body). **No font file and no font licence is kept in the repo.** Loaded from Google Fonts when a page is drawn (`pipeline/render/engine/page_tmpl.html:2`) or from the workspace's system fonts (`content/2026-12-14-nvidia-jensen-huang/visuals/charts.py:10-11`) | "Both are free under the SIL Open Font License." (`scripts/export_video.py:242`, a line the export writes into a text file). Nowhere else | Not recorded in the repo | Not in the repo. In this workspace, outside the repo: `/usr/share/fonts/truetype/google-fonts/ofl/anton/OFL.txt` and `/usr/share/doc/fonts-inter/copyright` ("License: OFL-1.1 and Apache-2.0") | The two licence texts in the repo. The export copies Inter's font files without the licence text (F14) |
| 7 | Sound effects | Six effects made by our own code (`pipeline/audio/sfx.py`) | "Sound effects made in code (no licences needed)" (`sfx.py:1`) | Own work | The code | Nothing |
| 8 | Music | None in either video | The plan: "No music until Albert picks a licensed track" (`channel/QUALITY_STANDARD.md:51`); "Music only from licensed libraries or generated tracks we own. Never a commercial recording." (`channel/POLICY.md:29`); "AI-generated music must be disclosed" (`POLICY.md:87`) | Nothing to record yet | n/a | A place to keep a track's licence, a box, and a fix to a fixed line in the upload sheet (F11) |
| 9 | Other companies' logos and trade marks | NVIDIA's wordmark, one SVG, on screen for 1.5 s at the start of video 2. Company names in titles and on cards | Source: "Wikimedia Commons, upload.wikimedia.org/wikipedia/commons/2/21/Nvidia_logo.svg (a trademark of NVIDIA Corporation)" (`content/2026-12-14-nvidia-jensen-huang/visuals/logos/SOURCES.md:5`). No licence or terms recorded. The repo's own view: "whether we do is a judgement for Albert, and for a lawyer if he wants one" (`POLICY.md:200-201`) | Not recorded | Albert's words asking for it (`SOURCES.md:5`; `memory/DECISIONS.md:89`) | The Commons page's own licence and trade mark notice. NVIDIA's rules for use of its marks. A checksum of the fetched file. Whether the symbol was cut away here (F6) |
| 10 | Our own name, logo and mascot | "Capital Unwrapped", the label logo, icon, banner, and The Analyst, all made by our code (`channel/brand/`, `channel/character/`) | "not checked: trademarks, Instagram, TikTok, X." (`research/2026-12-12_channel-name-options.md:4-5`); "Never copy or resemble an existing character (Nick Invests' mascot risk)" (`channel/STYLE.md:31`) | Own work; clearance not recorded | The handle and .com checks (`channel-name-options.md:3`) | A trade mark search for the name. A recorded side-by-side check of the mascot (F4) |
| 11 | Drawn likenesses of real people | Huang at three ages (`visuals/refs/huang_30.jpg`, `huang_53.jpg`, `huang_63.jpg`: I looked at all three, each is clearly an ink-and-wash drawing). A Buffett caricature on thumbnail B. Others drawn from a description and labelled | The repo's own rule: "a real person is drawn in our ink style, clearly a drawing, never photo-real and never an AI picture that could pass for a photograph ... never shows the person doing something they did not do as if it happened, and never humiliates" (`POLICY.md:192-194`); `channel/RULES.md:56-59`. The only outside source is YouTube's disclosure page (`POLICY.md:146-153`, read 13 Dec 2026) | Not recorded | The drawings; four picture reviews in `audits/` | How the three reference drawings were made and who approved them. Any note on the law of likeness where Albert lives or where the person lives. Whether YouTube lets a person ask for an AI likeness to be removed (F7) |
| 12 | Quotes from filings, speeches, papers, press releases, letters | One or two sentences at a time, each inside a ledger row. Saved copies in `content/<video>/research/sources/` (36 files for video 2) | "The SEC says its own content and EDGAR public filings are free to access and reuse" (`data/SOURCES.md:24`; link at `:50`, read 14 Dec 2026); "Yes, naming the document. Short quotes only" (`:25`); "As a credited short quote" (`:32`) | Yes for filings, by that line. For blogs, papers, letters and press: not recorded | A link and a read date for the SEC. Nothing for the rest | What "short" means. The position for sources that are not filings (F13) |
| 13 | YouTube research material | Lists of rival videos read with yt-dlp, their thumbnails (contact sheets kept in git), notes from a Gemini watch of rival videos, transcripts through vidIQ and NexLev | The repo's own rules only: "Never reuse another video's script, structure word for word, footage, charts or music." (`RULES.md:79`); "Never a fact in a video." (`data/SOURCES.md:35`) | Research only; not recorded | Nothing on YouTube's or Google's terms for automated reading | Those terms. The export copies the whole research folder (F12) |
| 14 | SEC EDGAR data and other public data | Yearly company figures pulled by `pipeline/facts/facts.py`; filings read by hand; US Treasury, BLS, FRED | "Public filing content: free to access and reuse (SEC webmaster FAQ, read 14 Dec 2026)" (`content/2026-12-14-nvidia-jensen-huang/research/data/edgar_NVDA.manifest.json:9`); "10 requests a second at most; a contact in the User-Agent" (`data/SOURCES.md:50`); FRED: "Check each series" (`data/SOURCES.md:29`) | Yes, "naming the filing" (`data/SOURCES.md:24`) | A link, a read date, and a checksum for each pull | A real contact address (F9). A saved copy of the SEC page. A checksum for filings saved by hand |
| 15 | Market data behind our own research results | Results worked out in the quant lab from Alpaca and Polygon prices | "licensed for our own use; their terms restrict passing it on or showing it publicly, as far as we could read them (second-hand, not legal advice)" (`data/SOURCES.md:33`); the Alpaca terms are "the document to read before any decision" (`:52`) | Showing results: yes by Albert's decision (`data/SOURCES.md:34`). What the vendors' terms say about published results: not read first-hand | A link to one vendor's terms | A first-hand read of both vendors' terms (F17) |
| 16 | Third-party skills and code | Eleven `yt-*` skills copied from jakeschincariol/youtube-agent-skill at upstream `a2feb21` (`.claude/skills/INDEX.md:14-29`). The watch tool, cloned outside the repo. Python packages | "MIT License / Copyright (c) 2026 Jake Schincariol", full text (`.claude/skills/YT_SKILLS_LICENSE:1-21`). Watch tool: "(MIT)" (`projects/youtube-studio/RUNBOOK.md:12`) | Yes for the skills: the saved text grants the right "to use, copy, modify, merge, publish, distribute, sublicense, and/or sell" (`YT_SKILLS_LICENSE:7-9`) | The licence file in the repo | The licence does not travel when one skill is packaged (F16). Licences of the Python packages are not listed (they are tools, not shipped) |

## 2. The seven points you asked me to look at

### (a) The voice
- **What the repo records about the right to shape a voice on that clip and use the result commercially:** one
  statement about the engine, "Chatterbox (Resemble AI, MIT licence, commercial use OK)" (`pipeline/voice/README.md:2-3`),
  with no saved proof. About the clip, and about Kokoro whose preset voice the clip is: nothing. The repo calls the clip
  "our own" (`README.md:3`; `channel/STYLE.md:34`).
- **Is the origin of the clip recorded precisely?** No. Recorded: its file name, "12 s", "Kokoro am_fenrir", in git since
  13 Dec 2026, copies in two Hugging Face datasets. Not recorded: the date it was made, the words spoken, the speed, the
  model files and their checksums, the command, who made it, the clip's own checksum.
- **"Fenrir"** in the repo is Kokoro's voice id `am_fenrir`, one of eight Kokoro voices tried
  (`research/voice-test/tts.py:5`). The repo does not record where Kokoro's voice of that name comes from, or whether it
  shares a name or a sound with a preset voice of any other product.
- Details and questions: F1.

### (b) Drawn likenesses and names in titles and thumbnails
- **What POLICY.md requires:** a drawing in our ink style, clearly a drawing, never photo-real; never shown doing what
  the person did not do "as if it happened"; never humiliating (`POLICY.md:192-194`). A name label the first time; no
  photos or footage we do not own; no invented quotes (`RULES.md:56-59`). "a dollar figure next to a person's name must
  be that person's money" (`POLICY.md:82-83`). A real person is never shown saying or advising what they did not
  (`POLICY.md:146-153`).
- **Buffett pilot.** Followed: thumbnail B is a drawn caricature with his name in words; thumbnail A shows no person;
  no photo; no wording that suggests he backs the channel (I looked at both images). Not followed: thumbnail A,
  "BUFFETT'S SECRET / $176 BILLION", puts a dollar figure that is Berkshire's float beside his name. The compliance
  review found it on 13 Dec and it is still open (`content/2026-12-12-buffett-real-engine/status.md:75`). One correction
  to my brief: the repo records that Buffett died on 1 Dec 2026 (`status.md:12`; `script.md:11`), so for him the
  question is a person who has just died, not a living one (F8).
- **NVIDIA video.** Followed: the three reference drawings are drawings; the opening shows his portrait with a name card
  (`visuals/hook_page.py:96-105`); thumbnails are not made yet (the folder holds two scripts only) and the planned words
  carry no controversy and "no NVIDIA logo, no photo" (`packaging.md:53-55`). Gaps: who approved the reference drawings
  and how they were made is not recorded; the safety reviewer never sees pictures inside the video; the upload sheet's
  facts for YouTube do not mention drawn real people (F7).

### (c) Chapter 7 of the NVIDIA script
- **Is every sentence tied to a saved filing?** Yes. The Sources line (`script.md:115`) cites rows c142, c143, c144, c145,
  c147, c148, c153, c154, c156, c157, c159 and c163. All twelve exist in `claims.yaml` (lines 1908-2239). Each names a
  saved file under `research/sources/` that exists: `nvidia-10q-2026-10-25.htm`, `nvidia-8k-2026-11-12-ceo-transition.htm`,
  `nvidia-8k-2026-11-23-reinstatement.htm`. I searched each saved file for the row's quote: all 21 quotes of rows c142 to
  c163 are there word for word (row c149 is our own sum and has no quote). Every spoken sentence of lines 90-95 carries
  the words of at least one of these rows. Three short clauses are ours and rest on a row's note, not on its `says`:
  "the finance chief", "so the numbers on our chart stand as filed", and "no filing gives a date for its end" (a
  negative claim, already marked for a second read before upload: `audits/2026-12-14_fact_review_draft5b_r2.md:29`).
- **Is the wording neutral?** Yes, in the main. No accusing word, no "lack of candor", the customer not named, nothing
  about private matters, "claims, not findings". Four points I would put to Albert or a professional are in F3.
- **Is "stale after 28 Dec 2026" a real control?** Yes: a date in 22 ledger rows, a date test in code
  (`pipeline/qa/contract_check.py:294-314`) and a box (`status.md:134`; template `:118`). I ran the test on a copy of the
  ledger: 0 failures on 27 Dec, 22 failures from 28 Dec. Its limits are in F2: it runs only at the upload stage; one
  typed date clears it for good; nothing looks again after publishing.
- **What POLICY.md says about allegations** (`POLICY.md:186-190`): before any accusing word about a living person the
  source-researcher reads the court or regulator record itself and the ledger row carries it; the script uses the
  record's own status word ("alleged, charged, convicted, pleaded guilty, settled without admitting, acquitted,
  overturned"); a later ruling is always said; opinion is said as ours; no nicknames; no guessing at motives or health.
  A false statement about a living person is a "Serious" correction: Albert is told the same hour (`POLICY.md:170`).
  A complaint or legal letter: stop, do not reply, tell Albert the same day (`POLICY.md:180-184`).

### (d) The NVIDIA wordmark and trade marks in thumbnails and titles
- Titles and planned thumbnails use names only, which POLICY allows ("Naming a company is always fine", `POLICY.md:200`,
  the repo's own statement with no source). The wordmark is in the opening only, on Albert's recorded words.
- Not recorded: the licence or notice on the Wikimedia Commons page, NVIDIA's own rules for its marks, a checksum of the
  fetched file. The file is shown colour-inverted on a band in our brand colours as the first image of the video. Three
  prompts and one check still say "no logos". Details: F6.

### (e) Platform rules: box, check or note
See the table in section 4.

### (f) SEC fair-access rules
- **Recorded:** "SEC asks every automated tool to name itself with a contact address ... Albert: put a real address here."
  (`data/sources.yaml:3`); "10 requests a second at most; a contact in the User-Agent" (`data/SOURCES.md:50`).
- **Does the code follow it?** In form, yes: every request carries a User-Agent. In substance, no: the contact is a
  placeholder, "Capital Unwrapped research contact@example.com" (`data/sources.yaml:5`; the fallback in
  `pipeline/facts/facts.py:70`; `data/feeds.yaml:9`). The rate is far below the recorded limit (two requests a run) but
  nothing in the code holds it there. About 45 filings were fetched by hand with no record of the header used. Details: F9.

### (g) Privacy
- **The rule:** one question in the compliance prompt, "Is anyone private (not a public figure) named?"
  (`pipeline/qa/compliance_review_prompt.md:27`), and one ledger note. `POLICY.md` itself has no line on private people.
- **Is it followed?** In the script and on screen, yes: the customer is not spoken and is blanked on the card
  (`visuals/spec.py:364`), the former executive is not named, Huang's family is not named (`script.md:18`), the personal
  matters in the filing were "Deliberately not given rows" (`claims.yaml:1925`).
- **In the repo:** the customer's name stands in the ledger (`claims.yaml:1909`, `:1920`, `:2133`, `:2142`, `:2149`,
  `:2157`, `:2173`) and in the saved filing. `research/winners.csv` keeps other channels' titles that name two people
  beside unproven claims (lines 30 and 51). The repo is recorded as private (`projects/youtube-studio/PROJECT.md:3`),
  but the export tool copies the whole `research/` folder into a library meant to be moved to other storage
  (`scripts/export_video.py:144`). Details: F12.

## 3. Findings, ranked by risk to the channel

Each has a label (REAL / cosmetic / safe-but-noted), a severity, the smallest fix, an effort (S, M, L), who decides, and
the exact question to answer.

### F1. The channel's voice: the rights and the origin are not evidenced
**REAL · high · effort S to look up and record, L if the voice has to change · Albert decides: yes**
- The voice in every video is Chatterbox shaped on a 12-second clip of Kokoro's preset voice `am_fenrir`
  (`pipeline/voice/README.md:2-3`; `pipeline/voice/job_full.py:23`).
- Chatterbox's licence is asserted in several places ("MIT", "commercial use OK": `pipeline/voice/README.md:2-3`, `:48`;
  `integrations/REGISTRY.md:19`; `memory/DECISIONS.md:24`) and saved nowhere. The text does not say whether "MIT" was
  read for the code, for the weights, or both.
- Kokoro has no licence recorded at all, only "free, open source" (`voice.py:1`; `research/voice-test/README.md:3`).
- The origin of Kokoro's `am_fenrir` voice is not recorded. Even so the repo states "Our voice is cloned from a synthetic
  clip and copies no real person" (`research/2026-12-13_agents-and-tools.md:51-52`), and a fixed line of code writes
  "the narrator is a synthetic voice that copies no real person" into every upload sheet as a fact for YouTube's AI
  question (`pipeline/publish/publish_prep.py:130-131`; `content/2026-12-12-buffett-real-engine/UPLOAD.md:73`). The
  compliance prompt asks the reviewer to confirm the same line (`pipeline/qa/compliance_review_prompt.md:43-44`).
- Why it ranks first: the voice is in every video, so an answer found later means voicing the whole back catalogue again.
- **Smallest fix:** one rights note beside the clip (a section of `pipeline/voice/README.md`) holding: a saved copy of
  Chatterbox's licence for 0.1.7 with its link and the day read; the licence line of the model card at revision
  `5bb1f6ee58e5`; Kokoro's licence and whatever its voice list says about `am_fenrir`; how the clip was made; the clip's
  checksum; Albert's yes. Until then, word the upload-sheet line as what is known.
- **What to look up, and where:** the LICENSE file of the Chatterbox repository at the 0.1.7 release and the model card
  of `ResembleAI/chatterbox` on Hugging Face (licence field, any text on consent, marking of output or acceptable use);
  the model card and voices page of Kokoro on Hugging Face and the licence of the `kokoro-onnx` project whose release
  the files come from (`voice.py:12`).
- **Questions for Albert (or a professional):**
  1. Do Kokoro's terms allow its `am_fenrir` output to be the seed of another engine's voice, for a channel that earns?
  2. What is `am_fenrir` built from: a real speaker, a blend, or another product's voice?
  3. Does Chatterbox's licence cover its weights as well as its code, and does its model card add conditions?
  4. Are you content to tell YouTube "copies no real person" before question 2 is answered?
  5. If any answer is unclear: a voice with a clean record (the repo already notes two routes: your own recorded voice,
     `content/2026-12-12-buffett-real-engine/audits/ai-sound-audit.md:33-34`, or a blind test of a successor,
     `pipeline/voice/README.md:61-63`). Changing now costs one video; changing after thirty costs thirty.

### F2. Chapter 7: the checks around it are weaker than the chapter
**REAL · high · effort S to M · Albert decides: no (tool fixes)**
- **The automatic accusation check does not see the chapter.** I ran `python3 -B pipeline/qa/safety_check.py
  content/2026-12-14-nvidia-jensen-huang`: "PASS  no accusation words (fraud, stole, convicted, alleged ...) in the
  narration", 0 FAIL. The word list (`pipeline/qa/safety_check.py:45`) has no "investigation", "lawsuit", "resign",
  "broke the law". I put chapter 7's nine sentences through the list: none is flagged. Of 20 plain test sentences, 17
  are missed, among them "The SEC sued him", "He was arrested", "under investigation", "misled investors", "sentenced to
  150 years", "What he did was illegal", "He violated securities law", "fined", "settled without admitting wrongdoing",
  "defrauded". Only "accused of fraud", "convicted" and "charged" are caught.
- POLICY's rule on living people is defined by that same list ("and the rest of the list in
  `pipeline/qa/safety_check.py`", `POLICY.md:187-188`). The team applied the rule here by judgement, which is to its
  credit, but the trigger is blind. Money disasters are one of the channel's three pillars
  (`projects/youtube-studio/STATE.md:14`); Enron, Madoff and Lehman are in `content/topics/2026-12-12_first-30-topics.csv`.
- **No test holds the check in place.** `evals/golden/safety_check.yaml` has 32 cases, all about advice or the narrator
  posing as an expert. None is about accusations, children's cues, disclosure lines, logos or music.
- **"sensitive: true" is a label only.** It is on 22 rows (c142 to c163). No code reads it (`contract_check.py`,
  `scripts/engine.py`) and it is not in the ledger's field guide (`content/_template/claims.yaml:14-30`).
- **The stale date is real but one-time.** It runs only at `--stage upload` (`contract_check.py:528`), so voice and
  render can be paid for after the date with no warning. Typing `rechecked: 2026-12-28` clears a row for good: on my
  copy, an upload on 1 Mar 2027 passes all 22 rows on a re-read made two months earlier. The check cannot tell whether
  anyone read anything.
- **Nothing looks again after publishing.** `status.md:133-144` has no box for it. The corrections rule
  (`POLICY.md:164-172`) covers errors, and a later development is not an error. `packaging.md:64` proposes a dated
  line in the description; it is a first thought, not yet a box.
- **The saved filings cannot be shown to be unchanged.** Files in `research/sources/` have no checksum (the manifest
  check covers `research/data/` only, `data/SOURCES.md:15-19`). Six chapter-7 rows have no link (c144, c145, c148, c150,
  c152, c153, `claims.yaml:1943-2085`), and the two 8-K exhibits carry no accession number.
- **Smallest fix:**
  1. Add the missing words to the list and add chapter 7's nine sentences plus a dozen others as golden cases that must warn.
  2. Give `sensitive: true` a meaning: at the upload stage a sensitive row needs `rechecked` within two days of the upload;
     at the voice and render stages warn when a sensitive row goes stale within seven days.
  3. Add a box after publishing: while a matter is open, read the sources again at 30, 60 and 90 days; if the status
     changed, a dated line in the description and the pinned comment, posted by Albert.
  4. Keep a checksum beside every file saved by hand, and the link and accession number on the six rows.

### F3. Chapter 7: four wording points and no legal read before publishing
**safe-but-noted · high stakes · effort S · Albert decides: yes**
The chapter is careful. These are the places where it departs from the filing's own words or leaves the filing's other
side out. I do not say any of them is wrong.
1. `script.md:91` says "whether that relationship broke U.S. law or NVIDIA's own policies". The filing says "whether such
   relationship resulted in any violation of U.S. law or our policies" (`claims.yaml:1920`). POLICY asks for "the record's
   own status word" (`POLICY.md:189-190`). The last fact review offered a softer line
   (`audits/2026-12-14_fact_review_draft5d.md:32`).
2. `script.md:95` says "Government bodies are also investigating", straight after the board's investigation of Huang. The
   filing lists many matters joined by "and/or" (`claims.yaml:2142`).
3. Left out, though in the same saved sources: the board "was satisfied with respect to his candor and his ability to lead
   NVIDIA" (`claims.yaml:1997`, `:2011`); what the board says it was told about evidence of law-breaking
   (`claims.yaml:2057`); and the ledger's own reading that "No charge, finding or settlement is reported"
   (`claims.yaml:2147`). Rule R5 asks for the other side (`RULES.md:50-53`).
4. On screen (`visuals/spec.py:364`) a card dressed as the 10-Q carries our own words, "A RELATIONSHIP WITH A FORMER
   EXECUTIVE OF A CUSTOMER". The script's note calls it a "document crop ... the investigation sentence highlighted"
   (`script.md:91`). POLICY says a paraphrase "says it is in our words" (`POLICY.md:150-153`).
Also: the chapter's picture is an imagined scene (Huang alone at a desk with a closed folder,
`visuals/background_prompts.py:106`).
- Albert's decisions are on file in his words: "Keep that line" (`brief.md:12-14`; `memory/DECISIONS.md:87`) and angle (a).
- POLICY brings a lawyer in only after a complaint (`POLICY.md:180-184`). Nothing provides for a read before publishing.
- **Questions for Albert (or a professional):**
  1. Do you want a media lawyer to read chapter 7 (six spoken lines and the cards at `spec.py:358-384`) before upload?
     The chapter is "one self-contained, removable block" (`script.md:3`), so the video can also go out without it (the
     payoff's two mentions of the investigation, `script.md:98-99`, would go with it).
  2. Should line 91 use the filing's own verb, and should the chapter add one sentence with the board's stated reason
     for reinstating him and the fact that no filing reports a charge or a finding?
  3. Which country's law applies to you as the publisher, and does it protect a fair report of a company's own filing?

### F4. The channel's own name has had no trade mark search; the mascot has no recorded comparison
**REAL · medium (large if it bites, cheap to check now) · effort S · Albert decides: yes**
- "Availability can change at any time; not checked: trademarks, Instagram, TikTok, X."
  (`research/2026-12-12_channel-name-options.md:4-5`). The channel, the domain and the handle are about to be claimed
  (`channel/LAUNCH.md:11`, `:16`), and `LAUNCH.md` has no box for a trade mark search.
- The style survey found seven finance channels with "Recurring drawn character + huge bold words, light background"
  and warned that one mascot "resembles a famous TV cartoon (do not copy)" (`research/2026-12-12_style-survey.md:8`,
  `:18`). The rule "Never copy or resemble an existing character" is written (`channel/STYLE.md:31`), but no side-by-side
  check of The Analyst against those seven is saved.
- The mascot's working name is a job title. YouTube's rule as the repo records it stops earnings for an AI persona that
  "presents itself as a human expert providing advice" on finances (`POLICY.md:62-64`), and the repo's answer is "no job
  title" (`POLICY.md:72-73`). Today the name is not on screen (the pilot's compliance review: "silent and unnamed on
  screen"). Nothing keeps it off screen.
- **Smallest fix:** a box in `LAUNCH.md` section 2 before "Channel created"; one saved sheet of The Analyst beside the
  seven mascots; one line in the safety check that fails if "the analyst" appears in a title, description or caption.
- **Question for Albert:** has anyone registered "Capital Unwrapped", or a close name, for video, education or financial
  information in the countries where the channel will earn? (Look up: the trade mark registers of your own country and
  of the United States at least; a professional search if the name matters to you.)

### F5. One picture in the pilot's opening was made by Kie.ai, not by the recorded model
**REAL · medium · effort S · Albert decides: yes (it changes an opening he approved)**
- `content/2026-12-12-buffett-real-engine/visuals/backgrounds/omaha_street.jpg` is the same picture as the panel
  labelled "nano-banana (Kie, $0.02)" in `research/image-models/compare.jpg`. I measured it: correlation 0.99 with that
  panel, 0.38 or less with the other five.
- It is used in the pilot's opening (`visuals/hook_page.py:44`, the "OMAHA · 1967" scene).
- The pilot's checklist says "63 background files (55 used in v6), FLUX.2 klein 4B" (`status.md:40`). The prompts file
  names klein 4B as its maker and adds that eight prompts were written afterwards, from pictures "made in early tests
  whose prompts were not saved" (`visuals/background_prompts.py:3-5`, `:68-76`). Kie.ai's terms and that model's terms
  are recorded nowhere (`integrations/kie.md`).
- Of those eight pictures, one has its maker on file (thumbnail B's scene, `thumbnail/make_thumbnail_b.py:3`) and one
  carries "klein4" in its name. For the other six no maker is recorded; `omaha_street` is one of them. Five of the six
  are used in the pilot (`engine`, `omaha_street`, `pipes`, `study`, `vault_room`). One, `study`, is the style reference
  every later picture is drawn from (`content/_template/visuals/background_prompts.py:14`).
- **Smallest fix:** redraw `omaha_street` with the cleared model (free allowance) and film that one scene again, or
  record the two sets of terms. Write the maker (model, host, date) beside every picture when it is drawn.
- **Question for Albert:** keep the Kie-made picture in the pilot's opening (then: what do Kie.ai's terms and the
  model's terms say about use on a channel that earns?) or redraw it?

### F6. The NVIDIA wordmark: taken from Wikimedia, no terms read, and the rule pages disagree
**REAL · medium · effort S · Albert decides: yes**
- Source and Albert's words are recorded (`visuals/logos/SOURCES.md:5`). Not recorded: the Commons file page and what
  it says about copyright and trade mark; NVIDIA's own rules for its marks; a checksum of the fetched file.
- "shown unaltered" (`POLICY.md:204`): the saved file's drawing area starts at x = 316.2
  (`visuals/logos/nvidia_wordmark.svg`, `viewBox="316.2 33.8 630.2 118.2"`), which suggests it was cut from a wider
  drawing. The note calls it "the official lettering, no symbol" and does not say whether the Commons file already had
  no symbol or whether it was removed here.
- How it is shown: colour-inverted to white (`visuals/hook_page.py:59`, `filter:invert(1)`) on an ink band with a red
  rule, our own brand colours, as the first image of the video for 1.5 seconds. The note's own aim is "never so as to
  suggest NVIDIA made, endorses or sponsors the video" (`SOURCES.md:7-8`).
- Pages that still say "no logos" with no exception: the compliance prompt (`pipeline/qa/compliance_review_prompt.md:38`),
  the art-director (`.claude/agents/art-director.md:14`), the compliance-officer (`.claude/agents/compliance-officer.md:20`)
  and the safety check's message (`pipeline/qa/safety_check.py:182`).
- No check covers it: the safety check reads the script's picture notes only (`safety_check.py:180-182`), and the
  wordmark is in `hook_page.py`, not in `script.md`.
- **Smallest fix:** add the Commons page link, its notice text, the checksum and "cropped here: yes or no" to
  `SOURCES.md`; add "unless `visuals/logos/SOURCES.md` records Albert's yes for this video" to the four pages; a small
  check that every file in `visuals/logos/` has a row and every logo a page uses is listed.
- **What to look up, and where:** the file's page on Wikimedia Commons; NVIDIA's own page on use of its logo and trade marks.
- **Questions for Albert:** (1) Do NVIDIA's own rules let an outside channel show its wordmark, in white, as the first
  image of a video that earns? (2) Is a wordmark-only cut of the logo acceptable to you as "unaltered"? (3) Would the
  name in our own lettering do for those 1.5 seconds, as the default rule says?

### F7. Likeness: nobody at the safety gate sees the pictures, and the answer for YouTube is fixed in code
**REAL · medium · effort S · Albert decides: yes (the answer to YouTube), no (the rest)**
- **How the reference drawings were made is not recorded.** `visuals/background_prompts.py` holds every scene's prompt
  but none for `refs/huang_30.jpg`, `huang_53.jpg`, `huang_63.jpg`; the self-check says only "drawn once from a front
  reference" (`audits/2026-12-14_pictures_selfcheck.md:52`).
- **Who approved them is not recorded.** The picture review prompt says "The brief lists who approved each reference and
  when" (`pipeline/qa/visual_review_prompt.md:47`). `brief.md` lists none. The process audit marks this "done 14 Dec"
  (`research/process/2026-12-14_process_audit.md:19`).
- **The compliance officer reads the script, the package and "both thumbnails as images"**
  (`.claude/agents/compliance-officer.md:12`; `pipeline/qa/compliance_review_prompt.md:11-14`). The same file asks it to
  check "a drawing that is clearly a drawing and shows nothing that did not happen" (`:20`). It is given no picture
  from inside the video, no reference drawing and no logo note.
- **The facts for YouTube's AI question come from one fixed line:** "the pictures are drawn (non-realistic)
  illustrations made with AI tools ... no realistic footage of real people, places or events"
  (`pipeline/publish/publish_prep.py:130-132`). It says nothing about AI drawings of real people in scenes we imagined
  (for example `background_prompts.py:106`, `:139`, `:148`). The repo records that YouTube's list of things to disclose
  includes "making a real person appear to say or do something they did not" and excludes "clearly unrealistic
  animation" (`POLICY.md:146-149`), and that "A label does not change recommendations or earnings; repeatedly failing to
  disclose realistic content can bring penalties" (`POLICY.md:88-89`). Which side an ink drawing of a real person falls
  on is a judgement nobody has written down.
- A small mismatch: `script.md:9` says "Quote card in Huang's name, drawn in ink, no likeness"; the opening shows his
  portrait three times (`visuals/hook_page.py:96`, `:98`, `:105`).
- Not recorded at all: whether YouTube lets a person ask for an AI-made likeness to be removed (look up: YouTube Help,
  the privacy guidelines and the links on the disclosure page the repo already cites, answer 14328491); any note on the
  law of likeness and caricature for a thumbnail that earns.
- **Smallest fix:** a `refs/SOURCES.md` per video (prompt, any picture given to the model, maker, date, Albert's yes);
  add the stills sheets, `refs/` and `logos/SOURCES.md` to what the compliance officer reads; let `publish_prep.py` list
  "drawn real people: <names>" and leave the answer to Albert.
- **Questions for Albert (or a professional):** (1) Was any photograph of Huang given to the image model to make the
  three reference drawings? (2) For a video with AI drawings of real people in imagined scenes, do you want to answer
  "Yes" to YouTube's question to be safe? (3) Is a drawn caricature of a living or recently dead person, with his name,
  on a thumbnail that earns, acceptable under the law of your country and theirs?

### F8. The pilot's package has open rights points and lacks two controls the template now has
**REAL · medium · effort S · Albert decides: yes**
- Thumbnail A breaks the repo's own rule (`POLICY.md:82-83`) and has waited on Albert since 13 Dec
  (`content/2026-12-12-buffett-real-engine/status.md:75`). Title A, "How Warren Buffett Turned Insurance Into $176
  Billion", has the same shape: his name beside a figure that is Berkshire's float. Albert approved title A; I flag it
  so that the choice is a knowing one.
- Thumbnail B shows the mascot with dollar-sign eyes beside a smiling caricature of a man who died two weeks ago
  (`audits/2026-12-13_compliance_review.md:15`, open).
- The death is the highest-stakes line in the video (`script.md:11`). Its ledger row has no saved copy and no link
  (`claims.yaml:40-47`).
- The pilot's checklist has no upload-day box (`status.md:87-95`), its ledger has no `stale_after`, and the ledger covers
  the hook only, so the upload-stage check cannot pass (`claims.yaml:1-7`). The title's "$176 Billion" is a year-end 2025
  figure that the next annual report will replace.
- **Smallest fix:** Albert's two choices; save the press release (or its link and exact words); add the upload-day box
  and a `stale_after` on the float figures.
- **Questions for Albert:** the wording of thumbnail A; a neutral face on thumbnail B; does title A pass your own rule?

### F9. SEC requests carry a placeholder contact
**REAL · medium · effort S · Albert decides: yes (which address)**
- Evidence: `data/sources.yaml:3-5`; `pipeline/facts/facts.py:63-70` (the same placeholder is the built-in fallback) and
  `:73-82` (no pause between requests; three tries); `data/feeds.yaml:9`; "Set a real contact ... before heavy use: the
  SEC asks for one" (`integrations/public-data.md:30`); "until then the placeholder stays" (`channel/LAUNCH.md:20`).
- The source-researcher fetched "about 45" SEC pages by hand for video 2
  (`content/2026-12-14-nvidia-jensen-huang/handoff/02-source-researcher-to-story-editor.md:61`, `:96`). No tool, header or
  pace is recorded for those.
- Why it matters: if the SEC blocks the workspace, the upload-day re-read of chapter 7 cannot be done.
- **Smallest fix:** a real address now (it need not wait for the channel); make `facts.py` refuse to call sec.gov while
  the address ends in example.com; a short pause between SEC calls; a `facts.py filing <link>` command so that filings
  saved by hand go through the same header and get a checksum (this also closes part of F2).
- **Question for Albert:** which email address may go in the header today?

### F10. Platform rules are recorded as links and dates, with one soft timer; one check is filed under "Later"
**REAL · medium · effort S to M · Albert decides: yes (the financial-promotion check), no (the filing)**
- No copy of any YouTube page is saved; `POLICY.md` holds our summary, the link and the day read. If a page changes,
  nothing shows what it said when we relied on it.
- One timer covers all YouTube rules: `last_policy_check: 2026-12-13`, every 60 days (`ops/engine.json:10-11`). When
  overdue it gives a WARN, not a stop (`scripts/engine.py:406-410`). The next read is due about 11 Feb 2027, after the
  change of 1 Feb 2027 that the page itself records (`POLICY.md:44-48`).
- Two items are second-hand and marked so (`POLICY.md:49-51`, `:134-144`). "Confirm on YouTube's page when we apply" has
  no box and no date.
- The "reused content" line points to "the 'YouTube monetisation' section above" (`POLICY.md:67-68`), which does not
  state that rule (`POLICY.md:5-11`). It has no source line of its own.
- No timer exists for anything that is not YouTube: the voice and image licences, Kokoro, fonts, SEC, FRED, vendor terms.
- "Albert is outside the US: check local financial-promotion rules before launching a finance channel" (`POLICY.md:26`).
  The only box sits in `LAUNCH.md` section 6, "Later, when the numbers arrive" (`channel/LAUNCH.md:46-49`), although the
  box itself says "before launching". Nothing stops the first upload while it is open.
- **Smallest fix:** save a dated text copy of each page read; one rights register (the table in section 1 will do) with
  a "last checked" date per row and a second timer; move the financial-promotion box to `LAUNCH.md` section 1.
- **Question for Albert:** which country's financial-promotion rules apply to you, and who will confirm that videos that
  explain and never advise fall outside them?

### F11. Music: there is a rule but nowhere to keep the proof
**REAL · low today, medium the day a track is added · effort S · Albert decides: yes (the source)**
- The rule is clear (`POLICY.md:29`, `:87`). The list of allowed sources sits under a heading marked SUPERSEDED
  (`channel/STYLE.md:37`, `:63-65`).
- The compliance prompt expects music "listed in `media.json` with its licence written beside it"
  (`pipeline/qa/compliance_review_prompt.md:39-40`); `media.json` has no such field and the template has no box.
- The safety check only warns when a file name looks like music (`pipeline/qa/safety_check.py:183-185`).
- The upload sheet says "no AI music" from a fixed line of code (`pipeline/publish/publish_prep.py:131`), whatever the
  video holds.
- **Smallest fix (before the first track):** a `music` entry in `media.json` (file, source, link to the licence, day
  read, covers a channel that earns, covers other platforms, credit line, AI-made or not, proof of download);
  `publish_prep.py` reads it; the safety check fails when it is incomplete.
- **Question for Albert:** which source will music come from, and does its licence cover a channel that earns and the
  same video posted on other platforms?

### F12. Research material and private names in git and in the export
**safe-but-noted · low to medium · effort S to M · Albert decides: yes**
- The research tools read YouTube's list pages with yt-dlp because "YouTube blocks full video pages from a cloud
  workspace" (`pipeline/research/README.md:32-33`, `:43-45`), and download rival thumbnails
  (`pipeline/research/prevideo.py:154`). YouTube's and Google's terms on automated reading are not recorded.
- Kept in git: rival thumbnails as contact sheets (`content/*/research/thumbnails.jpg`); other channels' titles that name
  two people beside unproven claims (`content/2026-12-14-nvidia-jensen-huang/research/winners.csv:30`, `:51`); full texts
  of NVIDIA blog posts and a research paper (`content/2026-12-14-nvidia-jensen-huang/research/sources/`).
- The export copies all of `research/` into the "Master Library" (`scripts/export_video.py:144`), which exists so that a
  video's folder "can easily be copied to another storage".
- `POLICY.md` has no written rule on private people (section 2, point g).
- **Smallest fix:** a line in `POLICY.md` ("a private person is never named; their name is not copied into our own
  files beyond the saved source"); keep only the video id for titles that name a private person; leave
  `thumbnails.jpg`, `winners.csv` and `research/sources/` out of the export, or mark that folder "internal, never share".
- **What to look up, and where:** YouTube's Terms of Service on automated access, and the terms of the YouTube Data API,
  to decide whether the lists should come from the official API instead.

### F13. Quotes: "short" is not defined, and only filings have a recorded basis
**safe-but-noted · low · effort S · Albert decides: yes**
- `data/SOURCES.md:25` and `:32` say "Short quotes only" and "a credited short quote". No length is given. In practice
  both scripts quote one or two sentences.
- The reuse line is about the SEC's own content and public filings (`data/SOURCES.md:24`). Nothing is recorded for a
  company blog, a press release filed as an exhibit, a research paper, or Berkshire's shareholder letters.
- **Smallest fix:** one line in `data/SOURCES.md` setting our own limit (for example one or two sentences from a
  source, never the heart of a short work) and a "not filings" row.
- **Question for a professional:** does "filing content is free to reuse" reach a company's own press release attached
  to a filing, and its blog?

### F14. Fonts: the licence is not in the repo, and the export copies font files without it
**safe-but-noted · low · effort S · Albert decides: no**
- Section 1, row 6. The licence file that sits beside Anton in this workspace says a copy may be redistributed
  "provided that each copy contains the above copyright notice and this license"
  (`/usr/share/fonts/truetype/google-fonts/ofl/anton/OFL.txt:56-58`). The export copies three Inter font files with a
  three-line note and no licence text (`scripts/export_video.py:238-242`). The font files may carry the notice inside
  them; I did not check.
- **Smallest fix:** keep the two licence texts in `channel/brand/` and copy them into the export's Fonts folder.

### F15. The image tool lets a non-commercial model be picked
**safe-but-noted · low · effort S · Albert decides: no**
- "never use `klein9` for a published picture" is a note (`integrations/others.md:24`). `pipeline/cf_image.py:6-8` still
  offers `klein9`, `dev2`, `phoenix` and `lucid` by name; only `klein4` has a recorded licence.
- **Smallest fix:** the tool refuses every model but `klein4` unless called with a "test only" switch, and writes the
  model's name beside each picture (this also closes part of F5).

### F16. Third-party skills: the licence stays behind when one skill is packaged
**cosmetic · low · effort S · Albert decides: no**
- The licence file sits one level above the skills (`.claude/skills/YT_SKILLS_LICENSE`). `scripts/package_skill.sh` zips
  one skill's folder only. The licence's own words: "The above copyright notice and this permission notice shall be
  included in all copies or substantial portions of the Software" (`YT_SKILLS_LICENSE:12-13`).
- Four of the skills were changed here on 14 Dec (a note at the top of each SKILL.md) and none has the `LEARNINGS.md`
  that `.claude/skills/INDEX.md:29` asks for.
- **Smallest fix:** a copy of the licence inside each `yt-*` folder.

### F17. The vendors' terms have not been read first-hand
**safe-but-noted · low now, medium before the first video that shows a lab result · effort S · Albert decides: yes**
- `data/SOURCES.md:33` and `:52`. Albert's yes covers showing results; whether each vendor's terms allow results worked
  out from its data to be published by a channel that earns is not recorded.
- **Smallest fix:** read both sets of terms, save the lines that matter with the day read, before the first such video.

### F18. Not recorded yet, and needed later
**safe-but-noted · low · Albert decides: yes**
- Sponsors and affiliate links: "out of scope for now" (`channel/GROWTH.md:116-117`); no disclosure rule is in `POLICY.md`.
  Needed before the first one.
- Who owns AI-made pictures and an AI voice: `POLICY.md:183-184` speaks of "our own drawings, our own voice". Whether
  the law protects them, so that the channel can act against a copy, is a professional's question.
- Who the publisher is (Albert in person or a company) and in which country: not in the repo. It decides F3 question 3
  and F10.

## 4. Platform rules: a box, a check, or only a note?

"Box" is a line in `content/_template/status.md`. "Check" is code in `pipeline/qa/safety_check.py`. Every YouTube rule
was last read on 13 Dec 2026 (`POLICY.md:41`, `:109`, `:120-121`); the next read is due about 11 Feb 2027 (a WARN).

| Rule, as POLICY records it | POLICY lines | Box in the template | Check in safety_check.py | Otherwise |
|---|---|---|---|---|
| Disclosure of altered or synthetic content | `:13-16`, `:85-91`, `:146-153` | Inside Albert's upload box (`:119`); the description lines (`:102`) | FAIL: description lacks "synthetic voice" (`:114-115`). WARN: no line saying the pictures are AI-made (`:116-117`). FAIL: realistic clips present but the flag is false (`:186-188`). Nothing on drawn real people; music only by file name (`:183-185`) | Compliance question 8. The facts for YouTube come from fixed code (F7, F11) |
| Mass-produced or repetitive content ("inauthentic") | `:5-11`, `:54-68`, `:134-144` | Own view present (`:33`); structure choices (`:27`); no background more than twice (`:62`) | WARN only: a phrase search for "our arithmetic" and the like (`:121-122`), and the brief's "Original angle" (`:123-125`). On the NVIDIA script the phrase search warns "none found" although the script says "we'll do the sums ourselves" and "we built our own chart" | A title-formula warning in the engine (`scripts/engine.py:420`). Compliance question 3. The November 2026 wave is second-hand |
| Earning thresholds | `:44-52` | None (a milestone in `business/TRACKER.md`) | None | One item is second-hand: "Confirm on YouTube's page when we apply" |
| Financial content, advice wording, no "AI expert" | `:22-26`, `:62-65`, `:70-73` | `:33`, `:42`, `:107` | FAIL: advice (`:94-95`), expert persona (`:106-107`), missing end line (`:112`), promise words in a title (`:96-97`). WARN: softer shapes. 32 golden cases | Compliance questions 1 and 2. The best-covered rule in the repo |
| Local financial-promotion rules | `:26` | None in the template; `channel/LAUNCH.md:49`, under "Later" | None | Never checked. No date (F10) |
| Children's content setting | `:18-20`, `:93-98` | `:119`, `:120`; channel setting at `channel/LAUNCH.md:27` | FAIL: `made_for_kids` not false (`:145`). WARN: children's words, "Like You're 5" in a title (`:147-150`) | The upload sheet tells Albert to look again after upload |
| Reused content | `:67-68`, `:30` | None (`channel/CHECKLIST.md:45`) | WARN: the words photo, footage, clip, logo in picture notes (`:179-182`) | `RULES.md:76-79`. Compliance questions 3 and 7. A note, in the main |
| Accusations about living people (our own rule) | `:186-190` | None | WARN: the word list (`:127-132`), which misses chapter 7 (F2) | Compliance question 4; the fact review prompt (`pipeline/qa/fact_review_prompt.md:34-35`) |
| Likeness (our own rule, plus the disclosure page) | `:192-194` | Drawn and labelled (`:64`); thumbnail B never a photo (`:100`) | None | The picture review against `refs/`. Compliance question 4, thumbnails only (F7) |
| Logos (our own rule) | `:197-205` | None | A WARN message that says "no logos", on script notes only | A `SOURCES.md` per video. No outside source read (F6) |
| Stale facts | `:174-178` | `:118` | In `contract_check.py`, not here: FAIL from the date | One-time (F2) |
| Corrections, complaints, legal letters | `:164-184` | `:126` | None | `business/corrections.csv` exists with its header |

## 5. What is good

- **Chapter 7 is handled the way a careful newsroom would.** Filings only; 22 rows, each with a saved copy; every quote
  found word for word; the customer blanked; the filing's charged words and personal matters deliberately left out and
  marked "Do not add them without Albert" (`claims.yaml:1925`); Albert's decision recorded in his own words; one
  removable block; nothing about it in the title or on a thumbnail; rival titles on private matters logged as "not used
  or copied" (`packaging.md:16`).
- **Publishing is Albert's alone**, and the repo caught on Google's own page that an API upload is now public unless set
  private (`POLICY.md:123-132`).
- **POLICY.md is honest about what it knows:** the day read, the link, first-hand or second-hand, old lines kept and
  marked rather than rewritten.
- **Real people are drawn, never photographed.** The three Huang references are plainly drawings. Three rounds of
  picture review compared each drawn Huang with the references.
- **Sound effects are made in code**, and there is no music until a licensed track is picked.
- **The third-party skills kept their licence file and the upstream commit.** Six outside repos were "read for ideas
  only", one with no licence was named as such (`research/2026-12-13_writing-repos-review.md:13`).
- **The image model's licence was read and its non-commercial sibling named.**
- **`data/SOURCES.md` answers "may we show it?" for every kind of fact,** keeps vendor prices off screen, and each pull
  has a checksum.
- **A procedure exists for corrections, complaints and legal letters,** and it says the right first thing: stop, do not
  reply, tell Albert.
- **The first compliance review earned its place:** it removed a death tag and caught the thumbnail wording.
- **Descriptions say plainly how the videos are made:** "Narrated with a synthetic voice and illustrated with AI tools".

## 6. What I did not check

- Anything on the web: no licence text, no YouTube page, no EDGAR copy, no Wikimedia page. I compared the ledger with the
  saved copies only; I cannot say the saved copies are what the SEC serves.
- The finished videos and the sound. I looked at both pilot thumbnails, the three reference drawings, the style
  reference, two comparison sheets and one background. I did not watch a render or listen to the voice.
- Whether the Hugging Face datasets are private (the repo says they are).
- Other branches. The video branch may be ahead of this one; `script.md` is headed "draft 5c" but its checksum is the
  one `status.md` gives for draft 5d.
- The whole of `contract_check.py` on the real folder (it runs a video's `spec.py`); I ran its stale-date test on a copy.
  `tests/check_repo.py` was not run, as instructed.
- The law. Tax, the publisher's identity, insurance, Shorts, the archive folder, the publish guard.

## 7. How I checked, and a note on the repo's state

Scratch files, all under `/tmp/setup_review/10/`:
- `quote_check.py`: each chapter-7 row's quote searched for in its saved file (all found).
- `fresh_test.py`: the stale-date test run on a copy of the ledger at six dates.
- `legal_probe.py`: the accusation word list run over chapter 7 and 20 test sentences.
- `img_match.py`: the pilot's street picture against the six panels of the comparison sheet.
- `safety_nvidia.txt`, `safety_buffett.txt`: output of the safety check, run with no byte-code written.

While I worked the repo moved under me, not by my hand: HEAD went from `16f6db0` to `de03d40` and then `5aeb541` (three
files: `.agent-team.yaml`, `requirements-tests.txt` and a new `scripts/clock.py`). None of the files cited above changed,
so every line number here holds for `16f6db0` and for `5aeb541`.
