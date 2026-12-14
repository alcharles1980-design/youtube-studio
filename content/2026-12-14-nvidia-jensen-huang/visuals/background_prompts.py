"""The drawn backgrounds for this video: one prompt per name. A record of what was drawn, and the maker.
usage (repo root): python content/<folder>/visuals/background_prompts.py [NAME ...]   draws every missing one (or the named
ones, redrawn) into visuals/backgrounds/NAME.jpg with Cloudflare FLUX.2 klein 4B (free daily allowance; key ~/.config/cu/imagegen.env).
Rules (channel/STYLE.md, FIRST_CUT.md, PILOT_LESSONS.md): one scene per prompt; no lettering, signs or words anywhere (P-rules:
fake lettering is the most common redraw); full-bleed, no empty halves; right era for every object (no screens before the
1980s); a named real person is described by age, hair, glasses and clothes and stands where their name card will go
(say "on the left half" / "right half"). Look at every picture before it goes in spec.py; log redraws as NAME_v2 with a comment.
The pilot's 55 prompts are the worked example: content/2026-12-12-buffett-real-engine/visuals/background_prompts.py."""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; REPO = HERE.parents[2]
STYLE = ("Storybook editorial illustration, ink outlines with flat warm watercolour, newspaper-cartoon style, full-bleed "
         "16:9 frame. No text, no letters, no words, no signs. ")
# The style reference keeps every video in the same drawn look. Use a picture with no people in it, or its people get copied.
REF = REPO / 'channel/brand/style-ref-background.jpg'   # a copy of the pilot's study.jpg (no people in it)
BG = {
 'example_office': "A small 1950s office: a wooden desk with a rotary telephone and a lamp, filing cabinets, a window onto a city street.",
}
if __name__ == '__main__':
    sys.path.insert(0, str(REPO / 'pipeline'))
    from cf_image import gen
    names = sys.argv[1:] or [n for n in BG if not (HERE / 'backgrounds' / f'{n}.jpg').exists()]
    for n in names:
        out = HERE / 'backgrounds' / f'{n}.png'
        gen('klein4', STYLE + BG[n], str(out), [str(REF)])
        from PIL import Image
        Image.open(out).convert('RGB').save(HERE / 'backgrounds' / f'{n}.jpg', quality=92); out.unlink()
        print('drew', n)
