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
 'spacex_pad_dawn': "A tall white two-stage rocket standing upright on a launch pad at dawn, a steel launch tower beside it, flat coastal land, pale orange sky, calm sea in the distance. No people. Rocket centred, plenty of sky above.",
 'atoll_rocket_dusk': "A small white rocket just after lift-off high over a tiny tropical Pacific atoll at dusk, a small puff of orange fire and smoke low over the turquoise sea, palm trees on a thin ring of sand, dark blue evening sky. No people.",
 'atoll_rocket_dusk_v2': "A single slim, plain white two-stage rocket, a long thin cylinder with a pointed nose cone, NO fins, NO windows, NO portholes, no markings, just after lift-off high over a tiny tropical Pacific atoll at dusk, a small puff of orange fire and smoke at its base, turquoise sea, palm trees on a thin ring of sand, dark blue evening sky. No people.",  # redraw 19 Dec 2026: v1 had fins and portholes; Falcon 1 was a slim finless two-stage rocket
 'atoll_rocket_dusk_v3': "A very tall, very thin plain white cylinder rocket with a smooth rounded nose, perfectly straight sides like a pencil, completely smooth with nothing attached to the sides, no wings, no fins, no side parts, no round windows, no dots, just after lift-off high over a tiny tropical Pacific atoll at dusk, small orange flame and smoke under it, turquoise sea, palm trees on a thin ring of sand, dark blue evening sky. No people.",  # v2 still had fins and a porthole
 'sea_debris_dark': "Dark night sea with a few pieces of a broken rocket and a thin trail of smoke falling toward the water from a dark blue sky, a tiny atoll with palm trees far away on the horizon. No people.",
 'sea_debris_dark_v2': "One single broken white rocket stage, a plain smooth cylinder tube with a ragged torn open end and no fins, no nose cone, no pointed parts, floating on its side half-sunk in a dark night sea, grey smoke rising from it into a dark blue sky, a tiny atoll with palm trees far away on the horizon. Nothing else in the water. No people.",  # redraw 19 Dec 2026: v1 debris read as artillery shells and spears
 'factory_cranes': "A huge rocket factory under construction: tall yellow cranes, steel frames, a half-built white rocket body lying in a giant hangar, stacks of steel beams, bright daylight. No people.",
 'dish_rooftops': "A row of village and suburban rooftops each with a small white flat satellite dish pointing at a clear blue sky, a farmhouse, a ship in a distant harbour, warm daylight. No people.",
 'dish_rooftops_v2': "Outdoor view of a sunny village street seen from a hill: many red-tiled rooftops, each with a small white flat satellite dish tilted at the sky, a farmhouse on the left, a harbour with a cargo ship and an airliner crossing the blue sky. Exterior only, no interior, no people.",
 'filings_desk': "A wide wooden desk covered with tall stacks of blank official document folders, binders and envelopes, a desk lamp, a magnifying glass, a window with soft light. No text on the documents. No people.",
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
