# Launch look-ups: the voice, the name, YouTube's rules (researcher, 29 Dec 2026)

All pages were read on 29 Dec 2026. Nothing was published, registered, signed up for or bought. This is not legal advice.
"Maker" means the maker's own page or file. Words marked "our reading" are inferences, not statements by a source.

## Answers first

### 1. The voice
**Clear**
- Chatterbox 0.1.7 ships an MIT licence, (c) 2025 Resemble AI. Saved in `research/licences/`.
- The weights repository at our revision `5bb1f6ee58e5` is labelled `mit`.
- Kokoro's repository, which holds the voice files, is labelled `apache-2.0`. MIT and Apache 2.0 allow commercial use of the software and weights.
- No disclosure duty for the watermark was found in the licence, the model card or the maker's product page. The watermark is applied by the 0.1.7 code.

**Not clear (no page answers these)**
- Where am_fenrir came from, and whether it resembles a real person or a commercial voice. The maker says nothing.
- Whether there is any limit on the audio the two models produce, or on using Kokoro audio as another engine's reference. Neither licence mentions output. Resemble only asks that a reference be a voice "you have permission to use".
- Our reading, a risk to note: the maker says some training audio was synthetic speech from large providers' closed voices, and "Fenrir" is also the name of a Google Gemini preset voice. That is a match of names, not proof.

**For Albert:** keep this voice with the wording "a synthetic, AI-made voice", or switch to a reference he owns before the first upload. Your proposed safe setting (`launch-safe-settings`) says to test a clean voice if the origin stays unclear. It stays unclear.

### 2. The name "Capital Unwrapped"
**Found**
- No channel, podcast, app or web result with exactly this name in the searches run.
- USPTO (United States): no mark with "capital" and "unwrap" together. 67 marks contain "unwrapped"; 19 are live, none in class 036 (finance), 9 in class 041 (education and entertainment).
- `capitalunwrapped.com` and `@CapitalUnwrapped` answered "not found" (they look free).
- Close names exist: `@UnwrappedCapital` (1 video), several "Money Unwrapped" channels and a "Money Unwrapped" podcast.

**Not searched (the tool was refused):** UK IPO, TMview (EU and many countries), WIPO, UK Companies House. EUIPO eSearch, Instagram, TikTok and X were not tried.

**For Albert:** run "capital unwrapped" and "unwrapped" on the pages in section B2 for his own country (phone browser is enough), or ask for a professional search. No legal opinion is given here.

### 3. YouTube's rules against `channel/POLICY.md`
The three kinds of content that cannot earn are unchanged. What is new or missing:
1. **Chapters and clickable links in descriptions need Advanced features**, as does applying to earn. Get Advanced before the first upload, or our source links and chapters will not work.
2. **Staying in the Partner Programme** from 1 Feb 2027 is now on YouTube's own page, with a third route POLICY does not have: 2 long videos or 5 Shorts every 90 days.
3. The upload question is now called **"AI use"**. Thumbnails made with AI are listed under production help that needs no disclosure.
4. A person can ask YouTube to **remove a realistic AI likeness** of themselves. Painted portraits are not mentioned either way.
5. YouTube **may switch off earnings after 6 months** without an upload or post.

Phone verification still gives videos over 15 minutes and custom thumbnails.

## A. Voice: details

### A1. Licences
| Item | What was read | Result |
|---|---|---|
| `chatterbox-tts` 0.1.7 code | source archive on PyPI, sha256 `ed8afae83819...2a187` as PyPI lists it | `LICENSE` is MIT. Copy: `research/licences/2026-12-29_chatterbox-tts-0.1.7_LICENSE.txt` |
| Weights, revision `5bb1f6ee58e50c3b8d408bc82a6d3740c2db6e18` | Hugging Face API file list and model card | licence field `mit`; the card says "Licensed under MIT"; **no LICENSE file in the weights repository** |
| `conds.pt` (the built-in default voice) | discussion 66 on the model page, opened 8 Dec 2026, "Confirm license on pinned Chatterbox conds.pt" | open, no answer. Our job loads the file, then replaces it with our clip (`pipeline/voice/job_full.py` line 41) |
| Kokoro-82M weights and `voices/am_fenrir.pt`, revision `f3ff3571791e` | Hugging Face file list and card | one `apache-2.0` label for the repository; no separate voice licence; no LICENSE file (404). Apache text saved: `research/licences/2026-12-29_apache-2.0_LICENSE.txt` |
| `kokoro-onnx` 0.7.0 (fallback runner) | source archive on PyPI | MIT, saved: `research/licences/2026-12-29_kokoro-onnx-0.7.0_LICENSE.txt`. Its README says "kokoro model and voices: Apache 2.0" (a third party's statement) and lists espeak-ng and phonemizer as GPL 3.0 |

The version of `kokoro-onnx` we actually used, and the checksums of our two model files, are not recorded and were not measured.

### A2. Origin of am_fenrir
- `VOICES.md`: male, target quality B, "H hours" of training data, grade C+, SHA256 prefix `98e507ec`. No origin, no person, no CC BY entry.
- Model card: training data was permissive or non-copyrighted audio, including "Synthetic audio" from closed text-to-speech models of large providers; open-model audio and "custom voice clones" were left out.
- Names (our reading): Google's voice list has Fenrir, Puck, Kore and Aoede; OpenAI's has alloy, echo, onyx and nova. Kokoro has American voices with all eight names.
- Not read: issues on `github.com/hexgrad/kokoro` and `github.com/resemble-ai/chatterbox` (this session has no access to those repositories). Hugging Face discussions are disabled on Kokoro's model page. Web search found no statement by the maker.

### A3. Commercial use, reference use, watermark
- Kokoro's card: "We welcome the deployment of the model in real use cases."
- Resemble's product page answers that Chatterbox is MIT and may be used in commercial products. This is about the models.
- Resemble's page also says Chatterbox is in its research archive and no longer a paid product.
- Watermark: "Every audio file generated by Chatterbox includes" PerTh (model card; `tts.py` line 271 in 0.1.7). The product page says removing it is against the intended use. We found no duty to tell viewers.
- Unknown: whether YouTube reads this watermark. YouTube says it may label content its systems detect as AI.

### A4. Our own record
`pipeline/voice/fenrir_ref.wav`: 12.00 s, 24 kHz mono, sha256 `1e70a55d152f3b06795ebc9fb4254e944f740ed6b70f34c55a80c19f13350a48` (matches `channel/RIGHTS.md` row 2). `research/voice-test/tts.py` is the Kokoro script of the voice test; the exact command that made the 12 s clip was not found.

## B. Name: details

### B1. What was found
| Where | Query | Result |
|---|---|---|
| [USPTO search](https://tmsearch.uspto.gov/search/search-information) (the public page's own search service; word mark fields) | `capital AND unwrapped`, `capital AND unwrap*`, `capitalunwrapped` | 0 rows each (a control query, `cyber AND unwrapped`, returned 1) |
| same | `unwrapped` | 67 of 67 rows: `research/data/2026-12-29_launch_lookups/uspto_unwrapped.tsv` |
| YouTube channel search | 5 queries | no "Capital Unwrapped"; "unwrap" matches in `youtube_channels.tsv` (first results page only) |
| YouTube video search | `"capital unwrapped"` in quotes | no results read from the first page |
| Apple podcasts (iTunes search) | `capital unwrapped` | 1: [Money Unwrapped](https://podcasts.apple.com/us/podcast/money-unwrapped/id1894881367), Harrison Capital Management |
| Apple apps (iTunes search) | `capital unwrapped` | 20 rows, none with "unwrap" in the name |
| Google Play | `"capital unwrapped"` | "No results" |
| Web search | `"Capital Unwrapped"` with finance, podcast, trademark | nothing with the name in the titles returned |

Nearest names:
- [Unwrapped Capital](https://www.youtube.com/@UnwrappedCapital): 1 video.
- [Money Unwrapped](https://www.youtube.com/@Money.Unwrapped): 427 subscribers; also [@MoneyUnwrappedTV](https://www.youtube.com/@MoneyUnwrappedTV), [@MoneyUnwrappedpodcast](https://www.youtube.com/@MoneyUnwrappedpodcast).
- [Tax Unwrapped](https://www.youtube.com/@TaxUnwrapped): 830 subscribers. [Fiscal Unwrapped](https://www.youtube.com/@FiscalUnwrapped): 55.
- Also Market, Finance, Wall Street, Cash and Company Unwrapped, all small or with no count shown.
- Live US marks with the bare word include [UNWRAPPED, class 041, Television Food Network](https://tsdr.uspto.gov/#caseNumber=76150859&caseType=SERIAL_NO&searchType=statusSearch) (a food programme, registration 2840652).

### B2. Searches Albert can run
| Register | Page | What happened to the tool |
|---|---|---|
| UK | https://trademarks.ipo.gov.uk/ipo-tmtext | 403 with a captcha |
| EU and many national offices | https://www.tmdn.org/tmview/ | "Request Rejected" |
| EU | https://euipo.europa.eu/eSearch/ | not tried |
| World | https://branddb.wipo.int/ | a challenge page (altcha) |
| UK company names | https://find-and-update.company-information.service.gov.uk/search/companies?q=capital+unwrapped | 403 |

Search `capital unwrapped`, then `unwrapped` limited to classes 9, 36 and 41.

## C. YouTube today, compared with POLICY.md

| Topic | YouTube's page today | POLICY.md | Verdict |
|---|---|---|---|
| [AI disclosure](https://support.google.com/youtube/answer/14328491) | Disclose AI or altered content "that seems realistic". Setting: Attributes, "AI use", on computer or mobile | "altered or synthetic content" box | renamed |
| same | Production help, including thumbnail, title, infographic, needs no disclosure; so does cloning one's own voice | not said | missing |
| same | A player label may appear for photorealistic content; the description label for animated. YouTube may label by itself; "No" can usually be chosen if it is wrong | partly | add the override |
| same | A synthetic narrator voice is in neither list | silent | unknown |
| same | Living people: making a real person appear to say or do what they did not is listed. Painted portraits are not mentioned | our rule: answer Yes | our rule is the cautious one |
| [Likeness](https://support.google.com/youtube/answer/2801895) | A person can file a privacy complaint about realistic synthetic likeness. Factors include disclosure, realism, parody or public interest | not there | missing |
| [Likeness detection](https://support.google.com/youtube/answer/16440338) | Channel owners over 18 can enrol; it matches faces, voice is being rolled out | not there | missing |
| [Monetisation](https://support.google.com/youtube/answer/1311392) | Generic or repetitive; unsatisfying or off-putting; AI personas on sensitive topics incl. finances. The newest dated note at the top is still 15 Jul 2025 | same | no change seen |
| [Entry and activity](https://support.google.com/youtube/answer/12843009) | From 1 Feb 2027: 1,000 subscribers plus 8,000 hours or 20M Shorts views. Active = 1,000 hours a year, or 1M Shorts views in 90 days, or **2 long videos or 5 Shorts every 90 days**. After dropping below, 90 days to reach the hours or views | activity rule second-hand, no upload route | changed: now first-hand |
| same | Members accept new terms by 31 Jan 2027 | not there | only matters once in the programme |
| [Joining](https://support.google.com/youtube/answer/72851) | Needs 2-step verification, Advanced features, AdSense; monetisation may stop after 6 months without upload or post | not there | missing |
| [Verification](https://support.google.com/youtube/answer/171664) | Phone: videos over 15 minutes, custom thumbnails, live, copyright appeals. One number, 2 channels a year | first two only | unchanged |
| [Feature access](https://support.google.com/youtube/answer/9890437) | Advanced: apply to earn, links in descriptions, pinned comments, A/B testing, **chapters**, multi-language, Content ID appeal | "A/B tests, pinned comments and more" | add the list |
| [Getting Advanced](https://support.google.com/youtube/answer/9891124) | Phone first, then channel history, or ID or video check (about 24 hours; not offered to all). Only the primary owner can verify; the page's error note also names Brand Accounts | partly | matters for `create-channel` |
| [Thumbnails](https://support.google.com/youtube/answer/72431) | Recommended 3840 x 2160, up to 50 MB | not there | minor |

Not re-checked: made for kids, end screens, mid-roll, advertiser guidelines, API rules.

## Open questions
1. Voice: keep, or a reference Albert owns (his decision; a professional for the large-provider question).
2. Did he create the channel as a personal channel or a Brand Account? It affects who can verify. Not created yet as far as the repo shows.
3. Which country's register matters (also asked in `financial-promotion-check`).

## Proposed lines (not applied)

### For `channel/RIGHTS.md`
- Row 1, add to "Evidence saved": "29 Dec 2026: MIT licence of 0.1.7 saved (`research/licences/2026-12-29_chatterbox-tts-0.1.7_LICENSE.txt`); weights revision labelled `mit`, no licence file there; watermark: no disclosure duty found (`research/2026-12-29_launch_lookups.md` A)." Change "Missing" to: "our own copy of the weights (Albert's call)."
- Row 2, add to "Missing": "29 Dec 2026: no maker's statement on am_fenrir's origin or on limits on its audio; Fenrir is also a Google Gemini voice name (a match of names, not proof)."
- Row 3, add to "Evidence saved": "29 Dec 2026: voices file sits under Kokoro's `apache-2.0` label; `kokoro-onnx` 0.7.0 is MIT (both licence texts saved)." "Missing": "the version used and checksums of the two model files."
- Row 10, add: "29 Dec 2026: web, YouTube, app stores and USPTO searched, no exact match found; near: Unwrapped Capital, Money Unwrapped. UK, TMview, WIPO not readable by tool."
- Row 17, add: "29 Dec 2026: YouTube does let a person complain about a realistic AI likeness (answer 2801895)."

### For `channel/POLICY.md`
```
## Re-read of 29 Dec 2026 (launch look-ups, research/2026-12-29_launch_lookups.md)
- The upload question is called "AI use" (Attributes). AI help with thumbnails, titles and infographics needs no disclosure.
- A person can ask YouTube to remove a realistic synthetic likeness of them (privacy complaint; answer 2801895).
- Advanced features are needed to apply to earn, and for links in descriptions, chapters, pinned comments, A/B tests and multi-language. Ask for them before the first upload. Only the primary owner can verify.
- From 1 Feb 2027 "active" means any one of: 1,000 watch hours in 365 days, 1M Shorts views in 90 days, or 2 long videos or 5 Shorts every 90 days (answer 12843009; this replaces the second-hand line of 13 Dec).
- Earnings may be switched off after 6 months with no upload or post (answer 72851).
```

## Sources (all read 29 Dec 2026)
- https://pypi.org/project/chatterbox-tts/0.1.7/ ; https://huggingface.co/ResembleAI/chatterbox/tree/5bb1f6ee58e5 ; https://huggingface.co/ResembleAI/chatterbox/discussions/66 ; https://www.resemble.ai/learn/models/chatterbox
- https://huggingface.co/hexgrad/Kokoro-82M ; https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md ; https://pypi.org/project/kokoro-onnx/0.7.0/ ; https://www.apache.org/licenses/LICENSE-2.0.txt
- https://ai.google.dev/gemini-api/docs/generate-content/speech-generation ; https://developers.openai.com/api/docs/guides/text-to-speech
- https://support.google.com/youtube/answer/ 14328491, 1311392, 72851, 12843009, 9890437, 9891124, 171664, 71673, 72431, 2801895, 16440338
- Registers and name searches: the links in section B.

## D. Follow-up: reference voices with a documented origin (29 Dec 2026)

All pages read 29 Dec 2026. Only licence pages, data cards, terms and file lists were read; no audio was downloaded or made.

### D0. Recommendation
Try two, in a blind test against today's voice:
1. **A donated voice from Kyutai's Unmute Voice Donation set.** The only third-party source found where the speaker signed up to voice cloning, with commercial use in the words.
2. **Albert's own voice.** No third party at all. It depends on whether he likes how he sounds.

A designed voice (Parler-TTS, D2) is the fallback if he wants no real person behind it.

| Source | Whose voice | Consent to synthesis | Cleaner than today's? |
|---|---|---|---|
| Unmute donation (CC0) | one volunteer each, unnamed | yes, written | **yes** |
| Albert's recording | Albert | his own | **yes, the most** |
| Parler-TTS, described voice | no chosen person; trained on audiobook readers | readers gave recordings to the public domain, not to voice synthesis | yes on origin (data is named); no on consent |
| VCTK (CC BY 4.0) | 110 volunteers, ID numbers | recorded to build speech synthesis; no consent wording seen | somewhat |
| CMU ARCTIC | paid or volunteer "voice talents" (bdl, rms: US male) | recorded to build synthetic voices; no consent wording seen | somewhat |
| LibriVox-based sets (Hi-Fi TTS, LibriTTS-R, Voice-Zero) | real readers, often named | none found for cloning | origin yes, consent no |
| Commercial voices | vendor's | vendor's | no |

Every licence here has one limit: a copyright licence is not permission about a person. CC BY 4.0 says "publicity, privacy, and/or other similar personality rights" are not licensed ([VCTK licence text](https://datashare.ed.ac.uk/bitstream/handle/10283/3443/license_text.txt)).

If a real person's voice is used (options 1 or 2), the proposed statement "We did not clone or imitate any real person's voice" (`channel/RIGHTS.md`) becomes false and must be reworded.

### D1. Unmute Voice Donation set
- [Data card](https://huggingface.co/kyutai/tts-voices): volunteers' voices "licensed as CC0"; collected June 2025 to February 2026; 228 voices passed verification. The file list holds 912 files, four for each of 228 IDs.
- [Terms of Use, 26 Jun 2025](https://kyutai.org/legal/Terms%20of%20Use%20-%20Unmute%20Voice%20Donation%20Project%20v1.pdf): donors are 18 or over, confirm the voice is their own, and accept that anyone may use it "for any purpose (commercial or non-commercial)", "subject to our Acceptable Use Policy". They also accept it may generate speech they did not make. French law.
- **Limits:** a donor may withdraw at any time; the [privacy policy](https://kyutai.org/legal/Privacy%20Policy%20-%20Unmute%20Voice%20Donation%20Project%20v1.pdf) says the voice is then deleted from the open datasets. Our reading: we would have to stop using it in new videos. Users must also follow data protection law.
- **Unknown:** where the Acceptable Use Policy is (not found; a web search shows an issue titled as asking exactly that, not opened); each donor's sex, accent and clip length (the files have ID names only, so a male English one has to be found by listening); what the donation page's consent boxes said (the page answered 502).

### D2. Voices designed from a text description
| Model | Licence | Training data named? | Note |
|---|---|---|---|
| [Parler-TTS Mini v1.1](https://huggingface.co/parler-tts/parler-tts-mini-v1.1) / [Large v1](https://huggingface.co/parler-tts/parler-tts-large-v1) | `apache-2.0` | yes: LibriTTS-R filtered and MLS English, both CC BY 4.0 | last changed Oct 2024 (Mini v1.1). "Random voice" from a description. Its 34 named speakers copy particular speakers: do not use them |
| [Maya1](https://huggingface.co/maya-research/maya1) | `apache-2.0` | no: "curated studio recordings" | says rights to voices and data are separate from the model licence |
| [Qwen3-TTS VoiceDesign](https://huggingface.co/Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign) | `apache-2.0` | not on the card | technical report not read |
| [VoxCPM2](https://huggingface.co/openbmb/VoxCPM2) | `apache-2.0` | no: "2M+ hours multilingual speech" | forbids impersonation; asks for labelling |
| [MOSS-VoiceGenerator](https://arxiv.org/pdf/2603.28086) | `apache-2.0` | yes: films and TV drama | **avoid**: actors' voices |

Unknown for all: whether a designed voice comes out close to one training speaker. No card rules it out. Parler's quality for a warm documentary male has not been heard.

### D3. Speech datasets
| Set | Licence words | Voice and consent | Fit |
|---|---|---|---|
| [VCTK 0.92](https://datashare.ed.ac.uk/handle/10283/3443) | "Creative Commons License: Attribution 4.0 International" | 110 English speakers; "originally aimed for" text-to-speech with speaker adaptation; the README has no consent wording | newspaper sentences, many accents; credit required |
| [CMU ARCTIC](http://festvox.org/cmu_arctic/) | "free for use for any purpose (commercial or otherwise)"; BSD-like notice | single speakers recorded for speech synthesis; `bdl` called experienced voice talent; US males `bdl`, `rms` | read sentences from 2003 to 2004, not documentary delivery |
| [Hi-Fi TTS](https://www.openslr.org/109/) | "License: CC BY 4.0" | 10 LibriVox audiobook readers | narration style; no cloning consent |
| [LibriTTS-R](https://www.openslr.org/141/) | "License: CC BY 4.0" | LibriVox readers, restored audio | same |
| [Voice-Zero picks in kyutai/tts-voices](https://huggingface.co/kyutai/tts-voices) | "Released under the CC0 licence" | four named LibriVox readers (e.g. `bill_boerst`, `peter_yearsley`) | identifiable people; [LibriVox](https://librivox.org/pages/public-domain/) says anyone may use its recordings "however they wish (even to sell them)", but says nothing seen about cloning |
| Expresso, EARS | CC BY-NC 4.0 | actors | **excluded**: non-commercial |

### D4. Commercial voices
None found that says its output may seed another engine.
| Vendor | Clause |
|---|---|
| [ElevenLabs use policy, 9 Oct 2026](https://elevenlabs.io/use-policy) | no use of Output to "develop, train, fine-tune, or improve any AI model or service" |
| [Google Cloud service terms](https://cloud.google.com/terms/service-terms) | no use of Generated Output "to develop a similar or competing product or service" |
| [Gemini API terms](https://ai.google.dev/gemini-api/terms) | no use "to develop models that compete with the Services" |
| [OpenAI terms, 1 Jan 2026](https://openai.com/policies/terms-of-use/) | no use of Output "to develop models that compete with OpenAI" |
| Amazon, Microsoft | no clause on this point found in the parts read; not cleared |

Our reading: ElevenLabs' wording is wide enough to catch a reference clip. The OpenAI and Gemini wording is about building models and does not clearly forbid it; it does not permit it either. Either way the voice belongs to the vendor, so none is cleaner than today's. OpenAI also asks users to disclose that its voice is AI-generated.

### D5. Albert's own recording on a phone
What our engine reads (first-hand, `chatterbox/tts.py` in 0.1.7, lines 184 to 198): the first 10 s shape the sound, the first 6 s prompt the delivery, and the whole file gives the speaker's identity. So **the first 10 s must be the best**.
- Record 30 to 60 s, keep the best 12 to 15 s. Resemble says 5 to 20 s.
- Quiet, soft room (curtains, bed, clothes); no fan, traffic, music or echo.
- Phone recorder set to WAV or the highest quality, noise reduction and effects off; about a hand's span or two from the mouth, slightly to one side.
- Read documentary text in the exact tone wanted, steady, no long gaps. The engine copies pace, accent and noise ([ElevenLabs recording guide](https://elevenlabs.io/docs/eleven-creative/voices/voice-cloning/instant-voice-cloning), another vendor's advice: consistent tone, about -23 to -18 LUFS, peak -3 dB).
- The room, settings and distance lines are general practice (ours), not from a source.
- Keep the raw file and a dated note: who spoke, when, for what.

YouTube lists cloning your own voice for voice-over as not needing disclosure ([answer 14328491](https://support.google.com/youtube/answer/14328491)). Unknown: whether he wants his voice public and recognisable, and how his accent sounds through the engine.

**Cleanliness does not remove the engine's own open points:** Chatterbox's training data was not examined here.

### D6. To add to "Proposed lines" (RIGHTS.md row 2, "Missing")
"29 Dec 2026: documented alternatives in `research/2026-12-29_launch_lookups.md` D: Unmute donated voice (CC0, written consent) or Albert's own recording. A real person's voice needs a new voice statement."
