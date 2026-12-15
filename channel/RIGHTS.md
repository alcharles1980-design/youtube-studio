# The asset-rights register (opened 14 Dec 2026, setup review)

Why this page exists: before the first upload nobody had written down, in one place, what we may use, on what terms, where
the proof is and what is missing. Review 10 of the setup review found 16 kinds of asset and an answer saved for only a few
(`research/process/2026-12-14_setup_review/10_rights_policy.md`). This is not legal advice and nobody here is a lawyer. A
row says what the repo records, where the evidence is and what is missing. **It states no licence from memory**: where a
licence is named, it is the repo's own wording or what the maker's page said on the day it was read, with the page in
`research/licences/2026-12-14_lookups.md`. Dates are Albert's day (US Eastern).

How to use it: every new kind of asset gets a row before it is used in a video. A row is closed only when its evidence is
saved in the repo (a dated copy or link, the licence line, who decided). Where Albert must decide, the question is at the
end, in one sentence each. Policy rules: `channel/POLICY.md` (section "Rights register" at its end points here).

## The register
| # | Asset | What the repo records | Evidence saved | Missing |
|---|---|---|---|---|
| 1 | Voice engine (Chatterbox, package 0.1.7, weights at revision `5bb1f6ee58e5`, run on a rented GPU) | "MIT licence, commercial use OK" (`pipeline/voice/README.md`, `integrations/REGISTRY.md`). The maker has archived it | Look-up of 14 Dec 2026: the model card's licence field and the maker's pages (`research/licences/2026-12-14_lookups.md`). The maker's pages also say every clip carries an inaudible watermark and that a reference voice should be one "you have permission to use" | The licence text of the pinned version and weights revision saved in the repo; whether the watermark must be disclosed; our own copy of the weights (Albert's call, `pipeline/voice/README.md`) |
| 2 | The reference clip the voice is shaped on (`pipeline/voice/fenrir_ref.wav`, 12 s, made from Kokoro's voice am_fenrir) | "our own Kokoro am_fenrir clip" | The file only; checksum measured by review 10: `1e70a55d152f3b06795ebc9fb4254e944f740ed6b70f34c55a80c19f13350a48` (sha256) | How and when the clip was made (text, speed, model files, command); the clip's checksum written beside it. Kokoro's own pages (look-up of 14 Dec 2026, second part) give **no origin for any of its voices** and do not say whether a voice matches a real person. They say part of the training audio was synthetic speech from closed text-to-speech models of large providers |
| 3 | Fallback voice (Kokoro through `kokoro-onnx`, voice am_fenrir) | "free, open source" | Look-up of 14 Dec 2026: the model card's licence field and training-data statement | The licence of the voices file and of `kokoro-onnx`; checksums of the two model files. The fallback was never tested for a whole video (`ops/FALLBACKS.md`) |
| 4 | Picture model (FLUX.2 klein 4B through our own Cloudflare worker; `klein4` in `pipeline/cf_image.py`) | "Apache 2.0, commercial use allowed (model card, read 14 Dec 2026)"; `klein9` is non-commercial and must never be used for a published picture (`integrations/others.md`) | Look-up of 14 Dec 2026 (model card and Cloudflare's announcement) | Cloudflare's own terms for pictures made on its service and for the free allowance; the maker's rules on pictures of real named people; a guard in `cf_image.py` so only `klein4` can be used for a published picture |
| 5 | Other picture makers used in early tests (a Kie.ai model and others, 12 Dec 2026) | no terms recorded | none | Which service made `omaha_street.jpg` (used in the pilot's opening) and five other early pictures; that service's terms. See question 6 |
| 6 | Fonts (Anton, Inter) | "free under the SIL Open Font License" (one line in `scripts/export_video.py`) | none in the repo (licence files sit in this workspace's system folders, outside git) | The two licence texts kept in `channel/brand/` and copied into the export beside the font files |
| 7 | Sound effects | made by our own code (`pipeline/audio/sfx.py`) | the code | nothing |
| 8 | Music | none in either video. Rule: no music until Albert picks a licensed track (`channel/QUALITY_STANDARD.md`); licensed libraries or tracks we own only, AI-made music disclosed (`channel/POLICY.md`) | none needed yet | A place for a track's licence (a `music` entry in `media.json`: source, link, day read, covers a channel that earns, covers other sites, credit line) before the first track |
| 9 | Other companies' logos and trade marks (NVIDIA's wordmark in video 2's opening; names in titles and cards) | Wikimedia Commons file, fetched on Albert's request ("the opening image should also feature the nvida logo too"; `channel/POLICY.md` section E); `content/2026-12-14-nvidia-jensen-huang/visuals/logos/SOURCES.md` | the file and its source line | The Commons page's own licence and trade mark notice saved with a checksum; NVIDIA's own rules for use of its marks; whether the symbol was cut away here (the file's drawing area suggests it was cut). Four pages still say "no logos" (`channel/POLICY.md` section E is the rule) |
| 10 | Our own name, logo and mascot ("Capital Unwrapped", the label logo, The Analyst) | made by our own code; "not checked: trademarks" (`research/2026-12-12_channel-name-options.md`) | handle and domain checks only | A trade mark search for the name; one saved side-by-side of The Analyst against the seven mascots the style survey found (`channel/STYLE.md`: never copy or resemble an existing character) |
| 11 | Drawn likenesses of real people (Huang at three ages; a Buffett caricature on thumbnail B) | our rule: drawn in our ink style, clearly a drawing, never a photograph, never shown doing what the person did not do, never humiliating (`channel/POLICY.md`, `channel/RULES.md`) | the drawings; four picture reviews in `audits/` | How the three Huang reference drawings were made (prompt; any photograph given to the model) and who approved them; whether YouTube lets a person ask for an AI likeness to be removed; the law of likeness and caricature where Albert lives and where the person lives |
| 12 | Quotes from filings, speeches, papers, press releases, letters | one or two sentences at a time, each in a ledger row, saved in `research/sources/`; "short quotes only", "naming the document" (`data/SOURCES.md`) | the saved copies | What "short" means (a written limit); the position for sources that are not filings; a checksum beside each file saved by hand |
| 13 | YouTube research material (lists of rival videos, their thumbnails, notes from watching them) | research only; "never reuse another video's script, structure word for word, footage, charts or music" (`channel/RULES.md`) | none on YouTube's or Google's terms for automated reading | Those terms; the export tool copies the whole `research/` folder (a private-names risk) |
| 14 | SEC EDGAR and other public data | "public filing content: free to access and reuse (SEC webmaster FAQ, read 14 Dec 2026)", a contact in the request header, 10 requests a second at most (`data/SOURCES.md`) | the manifest line; no saved copy of the SEC page | **A real contact address**: requests carry the placeholder `contact@example.com` (`data/sources.yaml`). About 45 filings were fetched by hand with no record of the header used |
| 15 | Market data behind our own research results | licensed for our own use; the vendors' terms on showing results "second-hand, not legal advice" (`data/SOURCES.md`); Albert's yes covers showing results | none first-hand | A first-hand read of both vendors' terms before the first video that shows a lab result |
| 16 | Third-party skills and code | MIT licence text saved (`.claude/skills/YT_SKILLS_LICENSE`) | the licence file | A copy of the licence inside each packaged `yt-*` skill; package licences are not listed (tools, not shipped) |

## Tonight's look-ups (14 Dec 2026): where the evidence is
All four are in `research/licences/2026-12-14_lookups.md`, with the page read and what it said in our words. None was
checked by a lawyer. They are pointers, not rulings.
- **Chatterbox** (Resemble AI): licence field `mit` on the model card; the maker's pages call it permissive; every clip carries a watermark; its own instructions say to use a reference voice you have permission to use. Not checked: the licence text of version 0.1.7.
- **Kokoro-82M**: licence field `apache-2.0`; trained on permissive or non-copyrighted audio, including synthetic audio from closed text-to-speech models of large providers; **its voice list gives no origin for any voice**. Not checked: the licence of the voice files.
- **FLUX.2 klein 4B**: the model card says Apache 2.0 and that outputs may be used commercially; Cloudflare announced it on 15 Jan 2026. Not checked: Cloudflare's own terms.
- **FLUX.2 klein 9B**: reported as non-commercial. Rule until read: never `klein9` or `dev2` for anything published.

## The voice statement (what to tell YouTube), our proposal
Today `pipeline/publish/publish_prep.py` writes into every upload sheet, as a fact, that the narrator "is a synthetic voice
that copies no real person", and the compliance prompt asks a reviewer to confirm it. Kokoro's own pages say it gives no
origin for any voice, so that sentence is **likely but not proven**. Our proposed wording, for Albert to accept or change:
"The narration is a synthetic (AI-made) voice. We did not clone or imitate any real person's voice." That says only what
we did. Until Albert decides, the box in `content/_template/status.md` (section 10) says not to write "copies no real person".
The edit of `publish_prep.py` is another builder's file (listed in `/tmp/setup_review/fix_E.md`, "For another builder").
A fallback that removes the question: condition the voice on a clip Albert owns outright (his own recording or a licensed
voice actor), then re-voice; changing now costs one video, changing after thirty costs thirty.

## Questions for Albert (or a professional), one sentence each, most important first
1. **Voice:** do you accept the proposed voice statement above for YouTube's question? And, for a professional: do Kokoro's terms allow its am_fenrir output to be the seed of another engine's voice for a channel that earns, and does a voice that may descend from a large provider's preset voice carry any restriction?
2. **Voice, the clean route:** do you want a reference clip you own outright (your own recording or a licensed actor), so the question goes away?
3. **Name:** has anyone registered "Capital Unwrapped", or a close name, for video, education or financial information in the countries where the channel will earn (a search of your country's register and the United States', or a professional search)?
4. **NVIDIA wordmark:** do NVIDIA's own rules let an outside channel show its wordmark, in white, as the first image of a video that earns; is a wordmark-only cut acceptable to you as "unaltered"; or should the name in our own lettering do for those 1.5 seconds?
5. **Drawn likenesses:** was any photograph given to the picture model to make the three Huang reference drawings; and for a video with AI drawings of real people in imagined scenes, do you want to answer "Yes" to YouTube's altered-content question to be safe?
6. **The pilot's opening:** keep the picture a different service made (`omaha_street`; then Kie.ai's terms must be read) or redraw it with the cleared model?
7. **SEC contact:** which email address may go in the request header today? (On 14 Dec 2026 you wrote "Will be posted on the account." Our reading: the channel account's contact email; until it exists, the placeholder stays and `facts.py` should not call sec.gov with it.)
8. **Financial-promotion rules:** which country's rules apply to you as publisher, and who confirms that videos that explain and never advise fall outside them? This is now a box before the first upload (`channel/LAUNCH.md` section 1).
9. **Chapter 7 of the NVIDIA video:** a media lawyer's read before publishing, yes or no; and should line 91 use the filing's own verb? (Asked in that video's `status.md` section 4; the spoken text is not changed without you.)
10. **Music:** which source, and does its licence cover a channel that earns and the same video on other sites?
11. **Publisher:** are you the publisher in person or through a company, and in which country? It decides question 8 and chapter 7's legal position.

## Review dates
Nothing here has a timer except the YouTube policy re-read (`ops/engine.json`, every 60 days, a warning only). Proposal
(ours): re-read rows 1 to 4 and 9 when a licence page changes or every 90 days, and write the day in the row.
