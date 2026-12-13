# Cheaper (and free) background images — 12 Dec 2026

## Result
- **Winner: FLUX.2 [klein] 4B on Cloudflare Workers AI, with 1-2 of our own images as style references.**
  Same newsprint look as Kie.ai nano-banana (see `compare.jpg`, `coins.jpg`), about 5-8 s an image.
- Albert is on **Workers Paid** (12 Dec 2026): no daily cap; a full video (~120-150 backgrounds) costs about $0.20-0.30.
- Cost: about 160 neurons per 1344x768 image (6 tiles x 26.05 + refs) -> **~55-60 images a day free**
  (10,000 free neurons a day, resets 00:00 UTC). Above that, Workers Paid: about $0.0017 an image.
- Licence: klein 4B weights are **Apache 2.0** (commercial use OK). klein 9B looked best but its weights are
  non-commercial (FLUX NCL), and it costs ~1,400 neurons (7 a day free, $0.015 after): not for the channel.
- Kie.ai nano-banana: $0.02 an image (keep as a fallback for hard scenes).

## Tested on the same prompt (compare.jpg)
| Model (Cloudflare) | Look | Neurons / image | Notes |
|---|---|---|---|
| flux-2-klein-4b | very close to the style | ~160 | **use**; style refs work |
| flux-2-klein-9b | most detailed | ~1,400 | non-commercial weights |
| flux-1-schnell | flat, off-style, square only | ~70 | no |
| leonardo lucid-origin | painterly | ~4,000+ | no |
| leonardo phoenix | semi-real | ~3,000+ | no |

## How to make one
`python pipeline/cf_image.py klein4 out.png "<prompt>" --ref a.png --ref b.png`
- Worker `cu-imagegen` on Albert's Cloudflare account (AI binding), key in `~/.config/cu/imagegen.env`
  (the worker stores only its SHA-256). A fresh workspace needs a new key + redeploy with the new hash.
- Prompt: start with "Match the drawing style, line weight and colour palette of the reference images exactly" + palette + "no words".
- Refs: `content/2026-12-12-buffett-real-engine/visuals/backgrounds/omaha_street.jpg` and `coins_klein4.jpg` (resize to 672x384).
- Python urllib needs a User-Agent header or Cloudflare returns 403.

## Other routes (not needed now)
- Self-host klein 4B (`black-forest-labs/flux2`, diffusers `Flux2KleinPipeline`) on Hugging Face Jobs L4 ($0.80/h):
  ~$0.001 an image, worth it only for 500+ images at once.
- A style LoRA (ostris/ai-toolkit) on ~30-80 of our best images would lock the look further; only if refs drift.
- ComfyUI for node workflows; not needed while one API call does the job.
- Gemini image API: free quota 0 (HTTP 429). Pollinations now needs a key.
