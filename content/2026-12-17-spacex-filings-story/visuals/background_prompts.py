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

 # ---- body backgrounds, 19 Dec 2026 (art-director, section 6). No people, no lettering, no logos anywhere.
 'incorporation_desk': "A wide wooden desk seen from above at a slight angle: a single large blank cream certificate with a red wax seal and a ribbon lying flat in the middle of the desk, a fountain pen, a brass desk lamp, a small potted plant, soft window light. The certificate is blank, with no writing. No people.",
 'piggy_bank_table': "A pink china piggy bank standing on a plain wooden table beside a small neat stack of blank envelopes and a few gold coins, a window with soft morning light behind, simple room. No writing. No people.",
 'nasa_table': "A long polished conference table in a bright office, two blank closed folders facing each other across the middle of the table, a small model of a slim white rocket on one side and a small model of a round space capsule on the other, tall windows with blue sky. No writing, no logos. No people.",
 'stepping_stones': "Four big flat stepping stones crossing a calm river in a line from the lower left to the upper right, each stone a little higher than the one before, a gold coin resting on each stone, green banks, a small white rocket model on the far bank, warm daylight, wide empty sky above. No writing. No people.",
 'open_book_desk': "A thick open book with blank pages lying on a wooden desk, a pencil lying across the pages, a mug and a small lamp, warm light from a window. The pages have no writing at all. No people.",
 'rocket_high_sky': "A slim plain white two-stage rocket, a long thin smooth cylinder with a pointed nose, no fins, no windows, no markings, climbing high above the dark blue Pacific Ocean, the curve of the Earth visible, a thin white smoke trail below it, deep blue sky fading to near black at the top. No people.",
 'stages_separate': "Two smooth plain white rocket stages in the dark blue sky just after separating, one stage directly above the other with a small gap and tiny puffs of white gas between them, both plain smooth cylinders with no fins and no windows, the lower stage tilted slightly toward the upper one, blue ocean far below. No people.",
 'dragon_capsule_orbit': "A small gumdrop-shaped white and grey space capsule with two small round thrusters, no windows with writing, floating in orbit above the blue curve of the Earth, a distant long space station with big solar panels in the background, black starry sky. No writing. No people.",
 'falcon9_pad_day': "A tall slim white single-body rocket standing upright on a coastal launch pad in bright daylight, a steel launch tower beside it, a smooth white nose cone, no fins, no windows, no markings, blue sky with a few clouds, flat green land and the sea beyond. No people.",
 'falcon9_pad_day_v2': "A very tall, very thin plain white cylinder rocket with perfectly straight smooth sides like a candle and a smooth rounded nose, nothing attached to its sides, no wings, no fins, no flared base, standing upright on a coastal launch pad in bright daylight, a thin steel launch tower beside it, blue sky with a few clouds, flat green land and the sea beyond. No people.",  # redraw 19 Dec 2026: v1 had a flared finned base
 'booster_landing': "A tall slim white rocket booster, a plain smooth cylinder with four thin landing legs folded out, coming down upright onto a round concrete landing pad on the coast, small puffs of exhaust and dust under it, blue sky, the sea behind. No writing. No people.",
 'satellites_deploy': "A rocket nose cone split open into two halves in the dark blue sky above the Earth, and a tall tidy stack of many flat grey rectangular satellites each with one small solar panel floating out of it, the blue curve of the Earth below, stars. No writing. No people.",
 'sky_satellites': "The blue curve of the Earth seen from space with hundreds of tiny flat satellites in long neat strings across the black starry sky, a thin glow of atmosphere, a few lines of tiny dots arcing over the planet. No writing. No people.",
 'world_map_arcs': "A flat illustrated world map in soft green and tan on pale blue sea, with many thin curved red arcs rising from launch sites on the coasts and flying out over the oceans, small dots at the starting points, parchment paper border cropped away. No writing, no place names. No people.",
 'exchange_hall': "A grand empty stock exchange hall with a high ceiling, tall arched windows, a big blank electronic board hanging on the far wall with rows of blank glowing panels, a brass bell on a stand in the foreground, polished floor. No writing, no numbers. No people.",
 'vault_door': "A huge round steel bank vault door standing open, thick bolts around its edge, a big wheel handle in the middle, inside the vault neat stacks of gold coins and sealed bags, polished floor, warm light. No writing. No people.",
 'data_centre_hall': "A huge modern data centre hall seen along a long aisle: dozens of tall black server racks with little green lights, cables overhead, cool blue light, big pipes along the ceiling, clean grey floor. No writing, no screens with words. No people.",
 'starship_launch': "A very tall stainless-steel rocket, a smooth shiny silver cylinder on top of a shorter silver booster, lifting off at dawn from a coastal pad with a huge cloud of orange flame and white smoke at its base, a steel launch tower beside it, pale orange sky. No writing. No people.",
 'orbit_satellite': "A large flat satellite with two long solar panels floating above the blue curve of the Earth, a faint dotted outline of a second larger satellite beside it, black starry sky, soft sun glow at the edge of the planet. No writing. No people.",
 'boardroom_empty': "An empty corporate boardroom: a long oval wooden table with ten leather chairs around it, tall windows with city skyline at dusk, a blank whiteboard on the wall, a pitcher of water and glasses on the table. No writing. No people.",
 'spaceport_coast': "A big new spaceport under construction on a flat green coastline: two tall steel launch towers, a wide concrete pad, tanks and cranes, a long road, marsh and trees, a few small white rocket parts lying on the ground, pale blue sky, the sea in the distance. No writing. No people.",
 'calendar_desk': "A wooden desk with a big paper wall calendar hanging behind it, the calendar grid blank with no numbers and no words, a few round red circles drawn on some squares, a pen and a coffee mug on the desk, soft window light. No writing. No people.",
 'radio_tower_field': "A tall steel radio tower with several round antenna dishes on top standing on a green hill, thin curved lines of radio waves spreading across a wide blue sky from the tower, a small white satellite high in the sky, a few farm fields below. No writing. No people.",
 'payslip_desk': "A wooden desk seen at a slight angle with one small plain pay envelope and a single blank pay slip lying on it, a few gold coins beside it, a desk lamp, a window with soft morning light. The pay slip has no writing and no name on it, just empty lines. No people.",
 'prospectus_page': "A very thick bound document lying open on a wooden desk, seen from above at a slight angle, the two pages covered in neat grey bars standing in for lines of text with no readable letters, a small paper tab marker and a pencil beside it, a lamp, warm light. No readable words. No people.",
 'risk_page': "A single large cream document page lying on a desk with a thick red line drawn down its left margin and a few grey bars standing in for lines of text with no readable letters, a red pencil resting on the page, a magnifying glass beside it, a lamp, a plain wooden desk. No readable words. No people.",
 'padlocked_certificates': "A neat stack of cream share certificates with ornate borders and blank centres, tied up with a heavy steel chain and a big brass padlock, lying on a wooden desk, a lamp and a window with soft light behind. No readable words. No people.",
 'dragon_docked': "A small cone-shaped white space capsule, a rounded cone with a flat blunt end, docked nose-first against the end of a long white space station module with big blue solar panels, the blue curve of the Earth below, black starry sky. No writing. No people.",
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
