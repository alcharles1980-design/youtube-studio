# Licence look-ups, 14 Dec 2026 (setup review; looked up on the web by the orchestrator session)

These are pointers to what each maker's own page said on the day, not legal advice. Each line gives the page and, in our own words,
what it said. Nothing here was checked by a lawyer. Where a page was not read, it says "not checked".

| Asset | Page read (14 Dec 2026) | What the page says, in our words | Not checked |
|---|---|---|---|
| Chatterbox text-to-speech (Resemble AI) | https://huggingface.co/ResembleAI/chatterbox (model card), https://www.resemble.ai/learn/models/chatterbox , https://resemble.ai/chatterbox | The model card's licence field is `mit`. The maker's pages call it a permissive MIT licence. Every clip it makes carries the maker's "PerTh" watermark (inaudible, meant to survive processing). The maker's own instructions say to use a reference clip of a voice "you have permission to use". | The licence text of the exact package version we pin (0.1.7) and weights revision; whether the watermark has to be disclosed anywhere. |
| Kokoro-82M (the engine that made our reference clip, voice am_fenrir; also our free fallback) | https://huggingface.co/hexgrad/Kokoro-82M (model card) | The licence field is `apache-2.0`. The card says the weights are Apache-licensed and that the model is used in commercial APIs; it says the model was trained only on permissive or non-copyrighted audio. The voices are listed in the model's VOICES.md. | VOICES.md itself and anything it says about the origin of the am_fenrir voice; the licence of the voice files (same repo, but the line was not read). |
| FLUX.2 [klein] 4B (image model for backgrounds, called as `klein4` in pipeline/cf_image.py through our own Cloudflare worker) | https://huggingface.co/black-forest-labs/FLUX.2-klein-base-4B (model card), https://developers.cloudflare.com/changelog/post/2026-01-15-flux-2-klein-4b-workers-ai/ | The 4B model's card says the weights are open under Apache 2.0 and that outputs can be used commercially; it also lists use conditions (no unlawful, defamatory or abusive use). Cloudflare announced the 4B model on Workers AI on 15 Jan 2026. | Cloudflare's own terms for images made on Workers AI; the free-allowance terms. |
| FLUX.2 [klein] 9B (`klein9` in pipeline/cf_image.py; NOT used for any background as far as the scripts show) | https://venturebeat.com/technology/black-forest-labs-launches-open-source-flux-2-klein-to-generate-ai-images-in , https://vercel.com/ai-gateway/models/bfl/flux-2-klein-4b | The 9B model is under a non-commercial licence (the 4B one is the only FLUX.2 model under Apache 2.0). | Whether a hosted call (Cloudflare) changes that. Safer rule: do not use `klein9` or `dev2` for anything published until this is read. |

Our reading (ours, not a maker's statement): the voice chain is Kokoro (Apache 2.0) -> a 12-second clip of its am_fenrir voice -> Chatterbox (MIT)
conditioned on that clip. Both licences are permissive by their makers' statements, so the open question is narrow: what Kokoro's VOICES.md says about
am_fenrir, and saving the licence texts next to this note.

## Added 14 Dec 2026, 23:50 ET: Kokoro's own pages on the voice am_fenrir

| Page read | What it says, in our words |
|---|---|
| https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md | The row for am_fenrir: a male voice, target quality B, between 1 and 10 hours of training audio, overall grade C+. The page gives NO origin for any voice and does not say whether a voice corresponds to a real person. It lists the model licence as apache-2.0 and has a "CC BY" column that is filled only for a few Japanese voices and one French voice; am_fenrir has no entry there. |
| https://huggingface.co/hexgrad/Kokoro-82M (model card, training data) | The model was trained only on permissive or non-copyrighted audio: public-domain audio, audio under licences such as Apache or MIT, and synthetic audio made with closed text-to-speech models of large providers. Synthetic audio from open models and custom voice clones were left out. Two CC BY datasets are credited (a Japanese one and the French SIWIS). |

What this means for the register (our reading, not legal advice):
- "The voice copies no real person" (the fixed answer in pipeline/publish/publish_prep.py) is likely but NOT proven by any page: the maker gives no origin for am_fenrir.
- The maker says part of its training audio was synthetic speech from large providers' closed models. As far as we know (not checked), "Fenrir" is also the name of a preset voice in one large provider's speech product. So the honest wording for YouTube is that the narration is a synthetic voice made with open-licensed models, and the open question for Albert or a professional is whether a voice that may descend from a large provider's preset voice carries any restriction. A fallback that removes the question entirely: condition the voice on a clip Albert owns outright (his own recording or a licensed voice actor).
