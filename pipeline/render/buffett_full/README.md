# Buffett pilot: full render (v1, 12 Dec 2026)
Output: 15:57, 291 beats (hook 9 + body 282), ~18 picture changes a minute (rule R1).
1. `voice_all.py` voices script-draft2.md sentence by sentence (Kokoro am_fenrir 0.9) -> vo/full.wav + sentences.json.
2. `bgs.py` = background prompts; made with `pipeline/cf_image.py klein4` + style refs (Cloudflare, ~$0.002 each).
   Saved in content/2026-12-pilot-buffett/backgrounds/.
3. `spec.py` = one entry per paragraph (background, camera, overlays per sentence). `build.py` + `page_tmpl.html` -> page.html.
4. `shootpart.py i n` films part i of n (Playwright, 30 fps); run two at once (~40 min for 15 min of video on 2 CPUs).
5. Concat parts, add the hook clip (pipeline/render/buffett_hook2) and the body voice, encode crf 24.
