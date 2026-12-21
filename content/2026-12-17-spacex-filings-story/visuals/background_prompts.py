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
_F1 = ("A slim two-stage rocket drawn as a straight smooth narrow white tube about fifteen times taller than it is wide, a lower stage and a slightly narrower upper stage joined at one thin dark ring, a small pointed nose cone, a flat plain bottom, nothing attached to its sides, completely finless, no wings, no legs, no flared skirt, no windows, no markings. ")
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
 # ---- 19 Dec 2026 (pictures review round 7, finding 3; body only): Falcon 1 slim, two-stage, finless; Starship as the ship on its booster. Drawn with klein4 (free allowance, $0), 3-4 candidates each, one picked and looked at.
 #      atoll_rocket_dusk_v4 is the BODY copy of the atoll scene (P8); the opening keeps atoll_rocket_dusk_v3 (Albert approved it 19 Dec 2026 03:56 ET).
 'atoll_rocket_dusk_v4': _F1 + "Just after lift-off high over a tiny tropical Pacific atoll at dusk, small orange flame and smoke under it, turquoise sea, palm trees on a thin ring of sand, dark blue evening sky. No people.",
 'rocket_high_sky_v2': _F1 + "Climbing high above the dark blue Pacific Ocean, the curve of the Earth visible, a thin white smoke trail below it, deep blue sky fading to near black at the top. No people.",
 'stages_separate_v2': "Both pointing straight up, vertical. Two smooth plain white narrow rocket stages in the dark blue sky just after separating, a tall narrow tube-shaped lower stage with a flat plain bottom and a shorter narrower upper stage with a pointed nose directly above it, aligned on one vertical line, with a small gap and tiny puffs of white gas between them, both perfectly finless with nothing attached to the sides, no wings, no flared base, no windows, blue ocean far below. No people.",  # 4th candidate of 4 was picked
 'starship_launch_v2': "Two tall stainless-steel rockets stacked: a very tall wide silver booster at the bottom, and on top of it a shorter silver spaceship with a pointed nose and two small flaps near the nose, both smooth shiny cylinders with a flat plain bottom, no fins or legs at the bottom of the booster, of the same width joined together at one ring, lifting off at dawn from a coastal pad with a huge cloud of orange flame and white smoke at the base, a steel launch tower beside it, pale orange sky. No writing. No people.",  # the picked one has small fins at the booster's base; a second round (4 candidates, grid fins + ship flaps) drew a single finned rocket or a jet beside it, none better, v2 kept
}

# ---- 20 Dec 2026 (R17, Albert's v2 notes): documentary scenes so every step sits on a full-frame picture. House storybook look kept; no text, no people, no logos.
BG.update({
 'dish_roof_close': "Close view of one small white flat satellite dish mounted on a tiled red rooftop, warm sunrise light, a clear sky with a few thin clouds, distant hills, a chimney beside it. No people. Full-bleed.",
 'ship_dish_sea': "A large cargo ship at sea under a bright sky seen from slightly above, containers stacked on deck, a small white flat dish on the bridge roof, white wake behind it. No people.",
 'airliner_clouds': "A white passenger aeroplane flying above a sea of bright clouds at sunset seen from the side, a small smooth bump on top of the fuselage, orange and pink sky. No people, no markings.",
 'phone_valley': "A smartphone lying on a flat rock in a green mountain valley with a wide open sky above, tiny satellites like dots in the blue sky, soft daylight. The phone screen shows only a simple signal-bars symbol. No people, no words.",
 'cash_stacks': "Neat stacks of banknote bundles piled high on a wide wooden table in a bank room, a few gold coins in front, window light, the notes show no numbers or words. No people.",
 'bond_certificates': "A tidy fan of blank cream certificates with red ribbons and wax seals lying on a polished bank counter, a brass desk lamp, a leather ledger beside them. No writing at all. No people.",
 'texas_fab_site': "A huge new factory under construction on flat dry Texas land: giant white building shells, tall yellow cranes, a water tower, long straight roads, big sky, late afternoon. No people, no signs.",
 'chip_wafers': "Shiny round silicon wafers on a clean conveyor inside a bright white laboratory hall, glowing blue light reflecting on them, robotic arms above. No people, no text.",
 'gpu_racks': "Rows of tall black server racks in a long corridor with thousands of small blue and green lights, cables overhead, cool light. No people, no text.",
 'datacentre_dusk': "A giant windowless data centre building at dusk with large cooling fans on the roof, high-voltage power lines and pylons leading to it, orange sky. No people, no signs.",
 'power_pylons': "A line of tall steel power pylons marching across a wide plain towards the sun low on the horizon, bright wires, warm light. No people.",
 'moon_lander': "A boxy cargo lander standing on the grey cratered surface of the Moon, the blue Earth small in a black sky behind it, long shadows. No people, no flags, no markings.",
 'catch_tower': "A very tall steel launch tower at dawn with two big steel arms reaching out holding a huge white rocket booster upright, a pale orange sky, calm sea behind. No people, no lettering.",
 'mission_control': "A dim control room with rows of empty desks and large blank screens glowing blue on the front wall. No people, no text on the screens.",
 'launch_night': "A white rocket lifting off at night from a coastal pad, a long bright orange flame and a column of white smoke lighting the clouds, stars above, dark sea. No people, no lettering.",
 'field_camp_dish': "A small desert field camp with two plain olive tents and a white flat dish on a tripod, a dusty track, long evening light. No people, no flags, no markings.",
 'car_factory': "A bright car assembly line with rows of unpainted car bodies hanging from rails and orange robot arms, a polished floor. No people, no logos.",
 'deal_table': "A long meeting table with two chairs facing each other, a single stack of blank papers in the middle and two pens, a window with city light behind, empty room. No people, no writing.",
 'bell_podium': "A big brass bell on a small podium on a stock exchange balcony overlooking a busy trading hall, golden light. No people, no text on screens.",
 'balance_scale': "A big old brass balance scale on a wooden table, one pan holding a stack of gold coins and the other pan holding a small model rocket, a soft window light. No writing.",
 'hourglass_coins': "A large hourglass on a desk with gold coins instead of sand, most of them already fallen to the bottom half, warm lamp light, dark wood. No people, no writing.",
 'blueprints_desk': "A wide drafting table covered in rolled and unrolled blue technical drawings of rockets, a ruler, a compass and a mug, warm lamp light. The drawings show only lines, no words or numbers.",
 'station_earth': "A white space station with long solar panels in orbit above the bright blue Earth with white clouds, black sky, sunlight glinting. No people, no flags, no markings.",
 'louisiana_coast': "A flat green marshy coast with winding creeks, a new rocket launch tower and a white rocket on a pad far away, low evening light, egrets in the water. No people, no signs.",
 'map_texas': "A warm vintage paper map of the state of Texas drawn as a simple outline with faint rivers and a single big red pin near the middle-east, soft shadows, a compass rose. No words, no letters, no numbers anywhere.",
 'map_pacific': "A vintage paper map of the central Pacific Ocean with a tiny ring-shaped atoll marked by a single red pin, dotted route lines, soft shadows, a compass rose. No words, no letters, no numbers anywhere.",
 'ledger_stack': "A tall stack of old accounting ledger books and a brass adding machine on a wide desk, green banker's lamp, warm light. The pages show no writing. No people.",
 'sunrise_earth': "The curve of the Earth at sunrise seen from orbit, a thin bright blue atmosphere line, a few small satellites glinting, deep black space. No people, no text.",
 'rocket_engines': "Close view of the bottom of a giant white rocket booster with a cluster of many dark engine nozzles, steel scaffolding and a floodlit factory hall around it. No people, no text.",
 'milestone_path': "A winding dirt road climbing a hill with five flat stone milestones, each topped with a gold coin, golden morning light, a tiny rocket on the hilltop. No writing on the stones.",
})


BG.update({
 'early_workshop': "A small cluttered engineering workshop in a rented warehouse, a handmade silver rocket engine on a workbench, welding tools, sketches pinned to the wall, warm lamp light. No people, no text.",
 'test_stand': "A rocket engine firing on an open-air steel test stand in a dusty field at dusk, bright orange flame and white exhaust, a few small sheds in the distance. No people, no text.",
 'falcon1_atoll': "A small slim white rocket standing on a simple launch pad on a flat palm-fringed coral atoll, blue Pacific all around, a handful of low sheds, bright tropical morning. No people, no text.",
 'nasa_signing': "A long wooden conference table with a blank folded agreement, two pens and two small blank flags, a model rocket and a model capsule, soft window light. No people, no text.",
 'landing_ship': "A rocket booster standing upright on a flat drone ship on a calm ocean, small tugboat nearby, sunset sky, orange glow. No people, no text.",
 'starlink_stack': "A tall stack of many flat Starlink-style satellites packed tightly inside an open rocket nose cone in a clean room, blue light. No people, no text.",
 'remote_home_dish': "A small remote wooden farmhouse on a green hillside with a white satellite dish on the roof, a dirt track, mountains behind, clear sky. No people, no text.",
 'cruise_ship_dish': "A large cruise ship at sea in sunshine with a white satellite dome on the top deck, blue water, a few clouds. No people, no text.",
 'airliner_cabin_wifi': "The inside of an airliner cabin with rows of empty seats and a small glowing wifi icon-less ceiling panel, soft blue light, windows showing clouds. No people, no text.",
 'starship_pad': "A giant stainless steel Starship rocket with its huge booster standing on a launch tower at a coastal pad, steam venting, dawn sky. No people, no text.",
 'louisiana_site': "A flat wetland coast with a big new construction site, cranes, cleared earth, survey stakes and a half-built concrete pad, marsh and water behind, hazy afternoon. No people, no text.",
 'datacentre_build': "Inside a huge half-finished data centre hall, rows of empty steel racks being installed, cable trays overhead, bright work lights, a forklift. No people, no text.",
 'ai_lab_screens': "A dark computing control room with a wall of blank glowing graph-less screens and rows of server racks with green lights, cool blue light. No people, no text.",
 'chip_cleanroom': "A silver clean-room fabrication hall with a robotic arm moving a shiny round silicon wafer, yellow light, glass walls. No people, no text.",
 'texas_prairie_site': "A wide flat Texas prairie with a new industrial building under construction, a water tower, long road, cattle fence, big blue sky. No people, no text.",
 'trading_floor_bonds': "A busy bond trading room with rows of empty desks and many blank monitors, stacks of paper certificates, bright office light. No people, no text.",
 'stock_exchange_floor': "A grand stock exchange floor with high ceilings, empty booths, a big blank ticker board and a brass bell, warm light. No people, no text.",
 'tesla_factory': "A bright modern electric car factory with rows of white car bodies on a long assembly line and orange robot arms. No people, no text.",
 'moon_surface_lander': "A small spidery lander standing on grey lunar dust with the blue Earth rising in a black sky. No people, no text.",
 'launch_control': "A launch control room with rows of desks, blank screens showing only a rocket outline and a countdown-less blue glow, big window to a pad at night. No people, no text.",
 'investors_table': "A glass meeting room with a round table, folders, coffee cups and a city skyline at dusk behind, empty chairs pushed back. No people, no text.",
 'rocket_factory_floor': "A huge rocket factory hall with several white rocket bodies lying horizontally on stands, overhead cranes, bright skylights. No people, no text.",
 'phone_in_sky': "A hand-less smartphone floating above a green field with a faint beam of light rising to a satellite in the sky, soft clouds. No people, no text.",
 'regulator_filing': "A government-style office desk with a tall stack of stamped but blank forms, an old typewriter and a wall clock, grey light. No people, no text.",
})

BG.update({
 'terafab_survey_site': "A bare flat Texas prairie plot with wooden survey stakes, orange marker flags, one tall construction crane and a bulldozer on cleared empty ground, nothing built yet, big sky, dusk light. No people, no text.",
 'louisiana_marsh_stakes': "An empty flat Louisiana marsh coast with survey stakes, orange flags and one crane on cleared ground, nothing built, no tower, no rocket, hazy afternoon. No people, no text.",
 'falcon1_lonely_pad': "A small lone rocket launch pad on a tropical atoll, empty gantry, sand and palm trees, early morning, calm sea. No rocket in flight, no people, no text.",
})
BG.update({
 'starbase_aerial': "An aerial view of a coastal rocket factory site with huge white hangars, a launch tower, tank farms and a long access road beside the sea, bright day. No people, no text.",
 'satellite_factory': "A bright factory hall with long rows of flat satellites stacked on racks and overhead cranes. No people, no text.",
 'earth_night_lights': "The Earth at night seen from orbit, glowing city lights and thin glowing network lines linking continents, black sky. No people, no text.",
 'ground_station_dishes': "A field of big white satellite ground-station dishes pointed at the sky under evening clouds, a small control building. No people, no text.",
 'storm_over_pad': "Dark storm clouds and a lightning flash over a rocket launch pad with a tower, wet ground, dramatic sky. No people, no text.",
 'two_towers_bridge': "Two glass office towers joined by a covered footbridge between them, city dusk, warm lit windows. No people, no text.",
 'broken_bridge_gap': "Two glass office towers with a footbridge between them that stops halfway with a gap in the middle, city dusk. No people, no text.",
 'solar_field_power': "A vast field of solar panels with power lines and a substation under a clear sky, golden hour. No people, no text.",
 'archive_shelves': "Tall library-style shelves of binders and filed documents in a quiet archive, one lamp, long aisle. No people, no text.",
 'rocket_night_hangar': "A white rocket standing inside a bright lit hangar at night, with scaffolding and cables, the open door showing darkness. No people, no text.",
})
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
