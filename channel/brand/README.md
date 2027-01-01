# Capital Unwrapped brand kit (built 12 Dec 2026)

Ready-to-upload files in `kit/`:

| File | Use | YouTube spec |
|---|---|---|
| icon-800.png | Channel profile picture (black, white C, red U) | 800 x 800, shown as a circle |
| banner-2560x1440.png | Channel banner (red band, logo, "How money really works", the Analyst) | 2560 x 1440; all key content inside the 1546 x 423 safe area |
| watermark-150.png | Video watermark (bottom-right "subscribe" badge) | 150 x 150, transparent |
| logo-transparent.png, logo-on-white.png, logo-on-black.png | Label logo for end cards, intros, socials | any |
| thumb-sample-*.png | Sample thumbnails (sample words only) | 1280 x 720 |

Make a thumbnail in the old look (layout 6, highlighter bar; videos since 30 Dec 2026 use `channel/PACKAGING.md` section 2):

    python channel/brand/brand.py thumb "LEAD LINE" "KEY WORDS" FACE out.png

FACE is 1-15 from channel/character/analyst.py (01 calm, 02 excited, 03 laughing, 04 wink, 05 smug, 06 money eyes,
07 thinking, 08 confused, 09 skeptical, 10 bored, 11 worried, 12 sad, 13 shocked, 14 terrified, 15 angry).
Words are upper-cased and shrink to fit; keep the lead to ~3 words and the key to ~2-3 words.
Rebuild every kit file: `python channel/brand/brand.py kit channel/brand/kit`. Needs playwright + Chromium.
