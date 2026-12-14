"""The pilot's drawn backgrounds: one prompt per name, and the maker.
usage (repo root): python content/2026-12-12-buffett-real-engine/visuals/background_prompts.py [NAME ...]
draws every missing one (or redraws the named ones) into visuals/backgrounds/NAME.jpg with Cloudflare FLUX.2 klein 4B.
The eight prompts under "written 13 Dec 2026 from the picture" were made in early tests whose prompts were not saved; they
describe the picture as it is, so a redraw comes out close but not identical. Rules: content/_template/visuals/background_prompts.py."""
import sys, pathlib
HERE = pathlib.Path(__file__).resolve().parent; REPO = HERE.parents[2]
STYLE = ("Storybook editorial illustration, ink outlines with flat warm watercolour, newspaper-cartoon style, full-bleed "
         "16:9 frame. No text, no letters, no words, no signs. ")
REF = REPO / 'channel/brand/style-ref-background.jpg'
BG = {
 'desk_overhead':"Overhead view of a cluttered newspaper editor's desk: folded newspapers, a coffee mug, a notebook, pencils, reading glasses, scissors, paper clips.",
 'stall':"A village market square with a small wooden insurance stall: a friendly clerk behind the counter, a wooden money box, a queue of families holding coins, cottages with tiled roofs behind, bunting, a dog, a cart.",
 'coins_box':"Close-up of an open wooden strongbox on a market table, filled with gold coins, a ledger book and quill beside it, more coins dropping in from above.",
 'storm_village':"The same kind of cottage village the morning after a storm: a few roofs with missing tiles, a fallen branch, workers on ladders repairing roofs, puddles, clearing sky.",
 'car_letter':"A kitchen table by a window: an opened envelope and letter, car keys, a mug, a cheque book, a calculator; through the window a family car parked in the driveway.",
 'highway':"An aerial view of a wide busy highway interchange full of cars and trucks, suburbs and trees around it, sunny day.",
 'insurer_office':"A large open-plan insurance office: rows of desks with clerks, filing cabinets, typewriters and computers, telephones, stacks of claim folders, wall clock.",
 'old_factory':"An abandoned old factory with rusting gates, broken windows, weeds growing through the yard, a faded empty sign board, crows on the fence.",
 'bank_lobby':"An old-fashioned bank lobby with marble columns, teller windows with brass bars, a queue of customers, a big vault door at the back.",
 'letter_desk':"A wooden desk in a modest office in Omaha: stacks of annual reports and letters, reading glasses, a can of soda, a desk lamp, a framed photo turned away, a window with plains beyond.",
 'flood':"A flooded small-town street after a hurricane: water up to car doors, floating papers and boxes, people in raincoats wading, a rescue boat, dark clouds.",
 'bond_vault':"A neat bank vault with shelves of bundled paper bond certificates in folders and tied ribbons, a ladder, a clerk counting.",
 'industry':"A panorama of American industry: a freight railway with a long train, power plant cooling towers, a factory, a candy shop, a furniture store, wind turbines, a pipeline, under a big sky.",
 'dc_1951':"A Washington DC downtown street on a cold winter Saturday morning in 1951: a closed office building with big doors, 1950s cars, snow on the pavement, a young man in a coat and hat walking toward the door.",
 'train_1951':"A 1951 passenger train arriving at a big city station platform, steam and smoke, porters, travellers with suitcases, a station clock.",
 'lobby_1951':"Three people in a 1951 office lobby on a snowy Saturday: an elderly janitor in overalls holding the front door, mop and bucket; centre, a skinny 20-year-old student in a long overcoat and hat stepping in from the snow; right, through an inner doorway, an executive of about 50 at a bare wooden desk with a fountain pen, rotary telephone and lamp. Wood panelling, wall clock, radiator, checkered floor. No computers or screens.",
 'office_1951':"A 1951 insurance executive's office on a winter afternoon: a dark-haired man of about 50 in a three-piece suit explaining across his desk to an eager 20-year-old student with a notebook; filing cabinets, rotary telephone, desk lamp, window with snowy rooftops.",
 'student_room':"A small 1950s student room in New York: a desk piled with books and financial manuals, a savings jar of coins, a radio, a bed, a window with fire escape.",
 'train_leave':"A train pulling away from an empty station platform at dusk, one lonely suitcase left on the platform, lamps lit.",
 'mill':"A big red-brick New England textile mill beside a river in the 1960s: smokestacks, a waterwheel channel, a parking lot with 1960s cars, workers at the gate, autumn trees.",
 'mill_inside':"Inside a 1960s textile mill: long rows of weaving looms, bobbins of thread, workers in overalls, overhead lamps, cotton fluff in the air.",
 'office_1964':"A 1964 textile mill boss's office: a stern man of about 65 with grey hair and a bow tie sits behind a heavy wooden desk signing a letter; a window behind him shows red-brick mill buildings and chimneys; wood panelling, a rotary telephone, a desk lamp.",
 'crossroads':"A crossroads on the open Nebraska plains with two roads splitting off in different directions, a blank wooden signpost with two arrows, fields, a farmhouse, wide sky.",
 'reinsure':'A 1986 reinsurance office: a calm Indian man in his mid-30s with glasses and a dark suit stands at the centre beside a large paper world map pinned on the wall, studying it; around him a few colleagues at desks with paper files, a telex machine, rotary telephones, a slide rule. Strictly 1980s: no flat screens, no laptops.',
 'big_risks':"A collage of huge unusual risks: an oil rig at sea, a rocket launching a satellite, a giant stadium, a cargo ship in a storm, a big bridge, arranged in one scene.",
 'newsroom_1976':"A busy 1976 insurance company office: metal desks with manual typewriters, rotary telephones, claim folders, worried clerks on the phone, 1970s suits, wall clock, filing cabinets, venetian blinds. Strictly 1970s: no computers or screens.",
 'tower_city':"A city skyline with one very tall office tower in the centre, rows of lit windows, smaller buildings around it, blue sky, birds.",
 'freight_plains':"A long freight train with many container and grain cars crossing the wide open plains at sunset, grain elevators and a small town in the distance.",
 'railyard':"A huge rail yard with many tracks, locomotives, a control tower, cranes loading containers, workers in hi-vis.",
 'lecture':"A university lecture hall with big chalkboards covered in charts and formulas, empty wooden seats, a lectern, tall windows.",
 'quant_office':"A modern investment firm office: rows of desks with several computer screens showing charts, glass walls, a whiteboard of formulas, plants. No logos.",
 'playground':"A sunny park playground with a seesaw in the centre, trees, a bench, a path, kids' bikes leaning on the fence.",
 'gov_building':'The front steps of a grand classical government treasury building, low angle, tall columns, no inscription, American flag, people in coats on the steps, bare winter trees, grey sky.',
 'steady_biz':"A street of steady old-fashioned businesses: a candy shop, a furniture store, a soda bottling plant, a jeweller, a paint shop, a small power substation, customers walking.",
 'hurricane_coast':"A hurricane hitting a coastal town: palm trees bending, waves crashing over a sea wall, wind-blown signs, dark spiral clouds.",
 'cliff_ladder':"A tall wooden ladder leaning over a deep pit, a man on the ladder holding a bag of money, the ladder starting to wobble, rocks below.",
 'rollercoaster':"A big wooden rollercoaster at a fairground with steep drops and climbs, a car full of passengers going over the top, crowds below.",
 'vault_door':"A massive round bank vault door standing open, polished steel and brass, light shining from inside, a guard standing by.",
 'balance':"A large old brass balance scale on a wooden table in a library, books stacked on each pan, perfectly level, warm light.",
 'omaha_modern':"A modern quiet office building in downtown Omaha in winter: a flag at half-mast, a few people walking past, snow on the ground, bare trees.",
 'calendar_wall':"An office wall with a big paper calendar, sticky notes, a clock and a window showing a snowy winter day.",
 'cash_machine':'A big old-fashioned brass and iron machine in a warehouse: a conveyor carries small factories, railway wagons and shops in at one end, and streams of gold coins pour out at the other end into a cart, which a worker pushes back toward the start of the conveyor.',
 'refill_box':'A wooden strongbox on a market table being refilled: as an old man takes a few coins out from one side, a queue of villagers drops new coins in from the other side; the box stays full; warm morning light, cottages behind.',
 'patient_bench':'A calm man in an old-fashioned suit and hat sits reading a newspaper on a park bench beside a huge growing mountain of gold coins with cranes; other people rush past checking their watches; autumn trees.',
 'legend_machine':'A curtain being pulled back on a theatre stage to reveal, instead of a magician, a large practical machine of pipes, gears and a coin hopper; a few audience members in the seats lean forward.',
 'abel_hq':'A modern glass and brick office building on a snowy downtown street in winter; a middle-aged man in a dark overcoat walks toward it with a briefcase; bare trees, a flag.',
 'lender_pays':'A comic scene at a bank counter where the roles are reversed: the bank clerk behind the counter is handing a bag of money and extra coins across to a surprised customer who is the one holding the loan papers; other customers stare.',
 'policy_box':'A big wooden box in an insurance office with two chutes: at one side old paper policies slide out and drop away, at the other side new paper policies slide in; the coins inside the box stay level; clerks watching.',
 'locked_door':'A crowd of ordinary investors in coats standing in front of a huge locked steel door with a giant padlock, some pushing, one reading a rulebook, one shrugging; a narrow corridor with lamps.',
 # v5 (13 Dec 2026, from the v5 pictures cold review): named people drawn beside their own card, 1951 street redrawn
 'reinsure_v5':'A wide 1986 reinsurance office: a calm Indian man about 35, black hair, glasses, dark suit, beside a world map; no other people. (klein4; man on the left half)',
 'nico_1967':'A quiet Omaha street in 1967: a small red-brick insurance office; a man about 60 in a grey suit and hat in the doorway, the only person. (fake sign lettering painted out)',
 'abel_hq_v5':'Winter downtown street, modern glass and brick office; a man about 64, short grey hair, glasses, dark overcoat, briefcase, walking toward the viewer; no other people.',
 'dc_1951_v5':'Washington DC, a cold grey Saturday in January 1951: closed stone office building, rounded late-1940s cars, bare trees, snow, a young man walking to the door. (drawn border cropped)',
 'blueprint_desk':'A drafting table, front view, with a hand-drawn blueprint of a coin-powered machine; plain wall above.',
 'saver_table':'A kitchen table, front view: piggy bank, blank budget notebook, calculator, coin jars, car keys; window behind.',
 # written 13 Dec 2026 from the picture (early-test prompts not saved)
 'coins_klein4':'A huge mountain of gold coins rising over a small town of red-brick shops, with construction cranes on its slopes adding more coins; tiny cars and people along the street at its foot; pale sky with birds.',
 'engine':'Inside a giant engine room: red pipes, brass gears and a big red wheel at the centre, walkways and gauges, gold coins pouring down into a pile on the floor, small workers on the gantries.',
 'omaha_aerial':'An aerial view of a small Midwestern city in the 1960s: blocks of red and blue brick buildings, tree-lined streets, a river with a steel bridge, wide plains beyond.',
 'omaha_street':'A quiet Omaha street in 1967: a small red-brick insurance office, a 1960s pale-blue car parked outside, two people walking past, autumn trees, a lamp post, blue sky.',
 'pipes':'A mountain of gold coins beside a town, with a long pipe running from the pile to factories and a white office building, cranes on the coin pile, chimneys with white smoke, blue sky.',
 'study':'An empty modern office: a wooden desk with a computer, lamp, stacks of papers and a mug, bookshelves, a pinboard with charts, a big window onto a city skyline at dusk. No people.',
 'vault_room':'A small office with an open steel safe full of gold coins, a desk with stacks of coins and an adding machine, bookshelves, a ceiling fan, a window with blinds, a framed picture of a ship.',
 'thumb_b_scene':'On the left third, a friendly caricature of Warren Buffett as a man in his 90s with white hair, thick black glasses, grey suit and red tie, arms crossed, smiling; behind on the right, a brass engine pouring gold coins onto a desk with a rotary phone; red-brick mill chimneys through the window. (Thumbnail B; PACKAGING.md recipe)',
}
if __name__ == '__main__':
    sys.path.insert(0, str(REPO / 'pipeline'))
    from cf_image import gen
    from PIL import Image
    names = sys.argv[1:] or [n for n in BG if not (HERE / 'backgrounds' / f'{n}.jpg').exists()]
    for n in names:
        out = HERE / 'backgrounds' / f'{n}.png'
        gen('klein4', STYLE + BG[n], str(out), [str(REF)])
        Image.open(out).convert('RGB').save(HERE / 'backgrounds' / f'{n}.jpg', quality=92); out.unlink()
        print('drew', n)
