"""R17 (Albert, 20 Dec 2026): every chart and panel sits ON a relevant picture, never on a bare grid. backdrop(name, mode) returns the 1920x1080 scene
chosen for that chart/panel (SCENE_MAP; the scene files are backgrounds/<scene>.jpg, drawn by background_prompts.py), cropped inside the drawn frame line,
then washed (charts: blurred, paper-tinted so ink text reads) or dimmed (panels: cards are opaque, so the scene stays strong)."""
import pathlib, hashlib
from PIL import Image, ImageFilter
HERE = pathlib.Path(__file__).resolve().parent
PAPER = (247, 245, 240)
SCENE_MAP = {
 # charts
 'cots': 'nasa_table', 'starlink_sales': 'sky_satellites', 'starlink_profit': 'balance_scale', 'rocket_sales': 'balance_scale', 'twotwentyfive': 'cash_stacks',
 'group_sales': 'ledger_stack', 'ai_vs_starlink': 'gpu_racks', 'attempts': 'calendar_desk', 'backlog': 'cash_stacks', 'calendar': 'calendar_desk',
 'cash': 'vault_door', 'compute': 'datacentre_dusk', 'customer_b': 'deal_table', 'doc': 'filings_desk', 'gap': 'hourglass_coins', 'good': 'sunrise_earth',
 'ipo': 'exchange_hall', 'launches': 'launch_night', 'lead_risk': 'boardroom_empty', 'nine': 'blueprints_desk', 'opsnine': 'balance_scale', 'orbit_plan': 'orbit_satellite_v2',
 'pfaa': 'rocket_high_sky_v2', 'pnoteone': 'incorporation_desk', 'payers': 'blueprints_desk', 'payslip': 'payslip_desk', 'perdollar': 'ledger_stack', 'qthree': 'cash_stacks',
 'qthreeseg': 'mission_control', 'reasons': 'gpu_racks', 'reuse': 'booster_landing', 'revsub': 'dish_roof_close', 'vote_pie': 'bell_podium', 'words': 'open_book_desk',
 # panels
 'aheadten': 'hourglass_coins', 'ai_sources': 'datacentre_dusk', 'aifirst': 'gpu_racks', 'airtwo': 'radio_tower_field', 'aisank': 'gpu_racks', 'alone': 'boardroom_empty',
 'anthropic': 'gpu_racks', 'appol': 'cash_stacks', 'ask': 'deal_table', 'backlog_def': 'ledger_stack', 'balance': 'balance_scale', 'berth': 'station_earth',
 'bonds': 'bond_certificates', 'bondsheld': 'cash_stacks', 'bothcash': 'cash_stacks', 'bridge': 'bond_certificates', 'build_def': 'blueprints_desk', 'buyers': 'exchange_hall',
 'cagr': 'ledger_stack', 'cantcover': 'hourglass_coins', 'cargo': 'dragon_docked', 'carried': 'stepping_stones', 'carry': 'satellites_deploy', 'cash_more': 'cash_stacks',
 'cashin': 'cash_stacks', 'cashnote': 'ledger_stack', 'cents': 'hourglass_coins', 'committee': 'deal_table', 'constellation': 'sky_satellites', 'custb': 'deal_table',
 'customers': 'dish_roof_close', 'dissolved': 'deal_table', 'dissq': 'boardroom_empty', 'edu': 'open_book_desk', 'fonea': 'atoll_rocket_dusk_v4', 'flight': 'catch_tower',
 'founded': 'incorporation_desk', 'founders': 'cash_stacks', 'fromhere': 'ledger_stack', 'gapten': 'hourglass_coins', 'grew': 'cash_stacks', 'growth': 'dish_roof_close',
 'gw': 'power_pylons', 'hardest': 'open_book_desk', 'incr': 'nasa_table', 'lthirtyfive': 'launch_night', 'landed': 'booster_landing', 'landing': 'booster_landing',
 'launch_share': 'world_map_arcs', 'leadthree': 'sky_satellites', 'lease': 'datacentre_dusk', 'lockup': 'padlocked_certificates', 'louisiana': 'louisiana_coast', 'merge': 'deal_table',
 'nasasix': 'nasa_table', 'notsame': 'balance_scale', 'onethird': 'deal_table', 'onlystar': 'dish_roof_close', 'opdef': 'ledger_stack', 'orbitq': 'orbit_satellite_v2',
 'payhow': 'milestone_path', 'payrest': 'dish_roof_close', 'paysfour': 'sunrise_earth', 'pile': 'vault_door', 'priv': 'rocket_high_sky_v2', 'prosp_flow': 'prospectus_page',
 'prospectus': 'prospectus_page', 'pulling': 'ledger_stack', 'purpose': 'nasa_table', 'quarters': 'ledger_stack', 'reading': 'balance_scale', 'recast': 'prospectus_page',
 'regd': 'filings_desk', 'rentout': 'gpu_racks', 'reuse_how': 'booster_landing', 'salestwo': 'balance_scale', 'salesthree': 'mission_control', 'sec': 'filings_desk',
 'shares': 'exchange_hall', 'shotq': 'open_book_desk', 'shotwell': 'payslip_desk', 'shrink': 'hourglass_coins', 'starl': 'dish_roof_close', 'starlink_what': 'satellites_deploy',
 'starshield': 'field_camp_dish', 'starship': 'deal_table', 'start': 'incorporation_desk', 'steady': 'deal_table', 'steps': 'milestone_path', 'struggle': 'payslip_desk',
 'sub_vs_launch': 'dish_roof_close', 'tbl': 'balance_scale', 'terafab': 'texas_fab_site', 'thennow': 'ledger_stack', 'three': 'spacex_pad_dawn', 'three_builds': 'rocket_engines',
 'three_q': 'boardroom_empty', 'three_reasons': 'gpu_racks', 'timesfoursix': 'cash_stacks', 'tlsix': 'nasa_table', 'tl_starlink': 'sky_satellites', 'trytwo': 'calendar_desk',
 'trythree': 'filings_desk', 'twice': 'gpu_racks', 'two_veh': 'dragon_capsule_orbit', 'tx': 'chip_wafers', 'use_of': 'blueprints_desk', 'vthree': 'sky_satellites', 'wages': 'payslip_desk',
 'watchthree': 'calendar_desk', 'who': 'open_book_desk', 'whonext': 'calendar_desk', 'whopays': 'balance_scale', 'yearly': 'gpu_racks', 'sales3b': 'mission_control',
 'fnfirst': 'falcon9_pad_day_v2', 'nextfour': 'sunrise_earth', 'rest': 'stepping_stones', 'silicon': 'exchange_hall',
 'doc0': 'incorporation_desk', 'doc1': 'risk_page', 'doc2': 'nasa_table', 'doc3': 'booster_landing', 'doc4': 'deal_table', 'doc5': 'boardroom_empty',
 'carry2': 'satellites_deploy', 'roll': 'rocket_high_sky_v2', 'sep': 'stages_separate_v2', 'tally': 'sea_debris_dark_v2', 'three_years': 'sky_satellites', 'prospectus2': 'prospectus_page',
}
CROPS = [(0.05, 0.05, 0.95, 0.95), (0.05, 0.12, 0.80, 0.92), (0.20, 0.05, 0.95, 0.82), (0.10, 0.10, 0.90, 0.88), (0.05, 0.20, 0.70, 0.95), (0.30, 0.08, 0.95, 0.90)]
# R17 / fact r35: a scene is content. The second and third scene of a picture come from NEUTRAL scenes only (desks, documents, offices, data centres, factories, generic sky, the dish); an event scene (a crash, a launch, a landing, a ceremony) appears only on the paragraph about that event.
NEUTRAL = ['balance_scale', 'blueprints_desk', 'boardroom_empty', 'calendar_desk', 'cash_stacks', 'deal_table', 'filings_desk', 'hourglass_coins', 'ledger_stack', 'open_book_desk', 'prospectus_page', 'risk_page', 'stepping_stones']
STAGE = [0]; VAR = [0]     # set by regen.py: an odd stage of a chart or panel sits on a second scene, so each step is a real picture change (R17 pace: >=25% of pixels)
import json as _json
PLAN = _json.load(open(HERE / 'scene_plan.json')) if (HERE / 'scene_plan.json').exists() and not __import__('os').environ.get('NOPLAN') else {'bg': {}, 'main': {}, 'pool': {}}
def scene_for(name):
    pl = PLAN.get('img', {}).get(f'{name}|{STAGE[0]}|{VAR[0]}')
    if pl: return pl
    k = SCENE_MAP.get(name, 'filings_desk')
    i = (STAGE[0] + VAR[0]) % 3
    if i:
        pool = sorted(set(NEUTRAL) - {k}); k = max(pool, key=lambda sc: hashlib.md5(f'{name}|{i}|{sc}'.encode()).hexdigest())
    return k
def _h(name): return int(hashlib.md5(name.encode()).hexdigest()[:6], 16)
def backdrop(name, mode='wash'):
    """-> 1920x1080 RGB. mode 'wash' (charts: blurred, paper at 60%), 'dim' (panels: scene stays strong), 'dimdeep' (dark theme)."""
    key = scene_for(name); src = Image.open(HERE / 'backgrounds' / f'{key}.jpg').convert('RGB'); W, H = src.size
    fx0, fy0, fx1, fy1 = CROPS[(_h(name) + STAGE[0] + VAR[0]) % len(CROPS)]
    c = src.crop((int(W * fx0), int(H * fy0), int(W * fx1), int(H * fy1)))
    # cover-fit
    k = max(1920 / c.width, 1080 / c.height); c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
    l, t = (c.width - 1920) // 2, (c.height - 1080) // 2; im = c.crop((l, t, l + 1920, t + 1080))
    if mode == 'wash':
        im = im.filter(ImageFilter.GaussianBlur(3)); im = Image.blend(im, Image.new('RGB', im.size, PAPER), 0.38 if (STAGE[0] + VAR[0]) % 3 == 2 else 0.5)
    elif mode == 'dim': im = Image.blend(im, Image.new('RGB', im.size, (10, 10, 10)), 0.42 if (STAGE[0] + VAR[0]) % 3 == 2 else 0.28)
    else: im = Image.blend(im, Image.new('RGB', im.size, (6, 6, 6)), 0.55)
    import numpy as np
    a = np.asarray(im).astype('float32'); rng = np.random.default_rng(_h(name) % 99991 + STAGE[0] * 7 + VAR[0])
    a += rng.normal(0, 14, a.shape[:2])[:, :, None]      # film grain: a drawn scene is never one flat colour (R17 frame fill)
    im = Image.fromarray(np.clip(a, 0, 255).astype('uint8'))
    return im

# ---- PL111: what each scene shows. An event scene may appear only in a paragraph whose spoken words hold one of its words (pipeline/qa/scene_events.py).
def _ev(event, *words): return {'kind': 'event', 'event': event, 'words': list(words)}
SCENE_TAGS = {p.stem: {'kind': 'neutral'} for p in (HERE / 'backgrounds').glob('*.jpg') if not p.stem.startswith(('ch_', 'cv_'))}
SCENE_TAGS.update({
 'atoll_rocket_dusk_v4': _ev('the first rocket on the atoll', 'atoll', 'kwajalein', 'first rocket', 'falcon 1'),
 'sea_debris_dark_v2': _ev('the Falcon 1 failure', 'failed', 'failure', 'failures'),
 'booster_landing': _ev('a booster landing', 'landing', 'landed', 'land', 'lands', 'reuse', 'reused', 'booster', 'boosters'),
 'catch_tower': _ev('a catch tower', 'catch', 'caught', 'tower', 'starship'),
 'falcon9_pad_day_v2': _ev('a Falcon 9 on the pad', 'falcon 9', 'falcon', 'launch', 'launches', 'rocket', 'rockets'),
 'launch_night': _ev('a night launch', 'launch', 'launches', 'launched', 'rocket', 'rockets'),
 'rocket_high_sky_v2': _ev('a rocket in flight', 'rocket', 'rockets', 'orbit', 'flight', 'launch'),
 'spacex_pad_dawn': _ev('a launch pad at dawn', 'launch pad', 'pad'),
 'stages_separate_v2': _ev('stages separating', 'stage', 'stages', 'separate', 'reusable', 'rocket', 'rockets'),
 'starship_launch_v2': _ev('a Starship launch', 'starship'),
 'dragon_capsule_orbit': _ev('a Dragon capsule in orbit', 'dragon', 'capsule', 'orbit'),
 'dragon_docked': _ev('Dragon at the space station', 'dragon', 'capsule', 'station', 'cargo', 'crew', 'delivery', 'deliveries', 'delivered', 'deliver'),
 'rocket_engines': _ev('Starship booster engines', 'starship'),
 'satellites_deploy': _ev('satellites being deployed', 'satellite', 'satellites', 'starlink', 'orbit'),
 'orbit_satellite_v2': _ev('a satellite in orbit', 'satellite', 'satellites', 'orbit', 'starlink'),
 'station_earth': _ev('a space station above the earth', 'station', 'orbit', 'earth', 'space'),
 'bell_podium': _ev('a market bell ceremony', 'bell', 'listed', 'listing'),
 'louisiana_coast': _ev('the Louisiana coast', 'louisiana', 'coast', 'gulf'),
 'car_factory': _ev('a car assembly line (Tesla)', 'tesla', 'car', 'cars'),
 'bond_certificates': _ev('bond certificates', 'bond', 'bonds'),
 'chip_wafers': _ev('chip wafers (a chip factory)', 'chip', 'chips', 'terafab', 'fab', 'semiconductor'),
 'incorporation_desk': _ev('the 2002 incorporation', 'incorporated', 'incorporation', 'founded', '2002'),
 'padlocked_certificates': _ev('the share lock-up', 'lock-up', 'lockup', 'locked'),
 'payslip_desk': _ev('pay and wages', 'wages', 'salary', 'salaries', 'payroll'),
 'phone_valley': _ev('phones and the valley', 'phone', 'phones', 'mobile', 'valley'),
 'piggy_bank_table': _ev('savings', 'saving', 'savings', 'piggy', 'save'),
 'power_pylons': _ev('power lines and electricity', 'power', 'gigawatts', 'gigawatt', 'electricity', 'energy'),
 'ship_dish_sea': _ev('Starlink on ships', 'ship', 'ships', 'maritime', 'cruise', 'carnival', 'maersk'),
 'texas_fab_site': _ev('a site in Texas', 'texas', 'terafab', 'fab', 'site'),
 'vault_door': _ev('a cash vault', 'vault', 'pile'),
 'sky_satellites': _ev('a satellite constellation (Starlink)', 'satellite', 'satellites', 'starlink', 'constellation'),
 'gpu_racks': _ev('AI computing racks', 'ai', 'computing', 'compute', 'data centre', 'data centres', 'chips', 'gpu'),
 'datacentre_dusk': _ev('a data centre', 'ai', 'data centre', 'data centres', 'computing', 'compute'),
 'data_centre_hall': _ev('a data centre hall', 'ai', 'data centre', 'data centres', 'computing', 'compute'),
 'dish_roof_close': _ev('a Starlink dish', 'dish', 'dishes', 'starlink', 'subscriber', 'subscribers'),
 'factory_cranes': _ev('a factory under construction', 'construction', 'factory', 'factories'),
 'spaceport_coast': _ev('a spaceport on the coast', 'spaceport', 'coast', 'launch', 'launches', 'rocket', 'rockets', 'florida', 'texas'),
 'nasa_table': _ev('a NASA agreement', 'nasa', 'agreement', 'milestone', 'milestones'),
 'dragon_a': _ev('a Dragon capsule', 'dragon', 'capsule'),
 'dragon_b': _ev('a Dragon capsule', 'dragon', 'capsule'),
 'dish_rooftops_v2': _ev('Starlink dishes on rooftops', 'dish', 'dishes', 'starlink', 'subscriber', 'subscribers', 'homes'),
 'airliner_clouds': _ev('an airliner (airline customers)', 'airline', 'airlines', 'airliner', 'aircraft', 'planes'),
 'exchange_hall': _ev('a stock exchange', 'public', 'exchange', 'stock'),
 'world_map_arcs': _ev('flight arcs on a world map', 'countries', 'global', 'world'),
 'field_camp_dish': _ev('a Starlink dish in the field', 'dish', 'dishes', 'starlink', 'remote'),
 'sunrise_earth': _ev('sunrise over the Earth', 'earth', 'orbit', 'space'),
 'radio_tower_field': _ev('a radio tower (airwaves)', 'spectrum', 'airwaves', 'radio', 'tower', 'purchases'),
 'mission_control': _ev('a mission control room', 'mission', 'missions', 'launch control'),
 'milestone_path': _ev('a path of milestones', 'milestone', 'milestones'),
 'data_centre_hall': _ev('a data centre hall', 'ai', 'data centre', 'data centres', 'computing', 'compute'),
 'early_workshop': _ev('the early workshop', 'incorporated', 'founded', 'private money', 'first rocket'),
 'test_stand': _ev('an engine test stand', 'engine', 'engines', 'test', 'tests'),
 'falcon1_atoll': _ev('Falcon 1 on the atoll', 'falcon one', 'falcon 1', 'atoll', 'kwajalein', 'first rocket'),
 'nasa_signing': _ev('the NASA signing table', 'nasa signed', 'agreement', 'signed', 'contract'),
 'landing_ship': _ev('a booster landing on a ship', 'landed', 'landing', 'lands', 'reused', 'reuse'),
 'starlink_stack': _ev('stacked Starlink satellites', 'satellites', 'starlink'),
 'remote_home_dish': _ev('a dish on a remote home', 'subscribers', 'homes', 'dish', 'dishes', 'starlink'),
 'cruise_ship_dish': _ev('a dish on a ship', 'ships', 'ship', 'cruise', 'maritime'),
 'airliner_cabin_wifi': _ev('an airliner cabin', 'airlines', 'airline', 'aircraft', 'airliners'),
 'starship_pad': _ev('Starship on the pad', 'starship'),
 'louisiana_site': _ev('a construction site on the Louisiana coast', 'louisiana'),
 'datacentre_build': _ev('a data centre being built', 'data centres', 'data centre', 'computing'),
 'ai_lab_screens': _ev('an AI computing room', 'ai', 'artificial intelligence', 'xai', 'computing'),
 'chip_cleanroom': _ev('a chip clean room', 'chips', 'chip', 'terafab', 'fabrication'),
 'texas_prairie_site': _ev('a site on the Texas prairie', 'texas', 'terafab'),
 'trading_floor_bonds': _ev('a bond trading room', 'bonds', 'bond'),
 'stock_exchange_floor': _ev('a stock exchange floor', 'shares', 'share sale', 'public', 'exchange'),
 'tesla_factory': _ev('a car factory (Tesla)', 'tesla'),
 'moon_surface_lander': _ev('a lander on the Moon', 'moon', 'lunar'),
 'launch_control': _ev('a launch control room', 'launches', 'launch', 'missions'),
 'investors_table': _ev('an investor meeting room', 'investors', 'investor', 'committee', 'board'),
 'rocket_factory_floor': _ev('a rocket factory hall', 'rockets', 'rocket business', 'factory'),
 'phone_in_sky': _ev('a phone linked to a satellite', 'phone', 'phones', 'direct to cell'),
 'regulator_filing': _ev('a regulator filing desk', 'faa', 'regulator', 'filed', 'filing index'),
 'moon_lander': _ev('a lander on the moon', 'moon', 'lunar', 'lander'),
 # R18 archive photos (NASA, visuals/sources.yaml): each tied to the words of the paragraph it may appear in (PL111) and to its real subject (R18b)
 'nasa_ksc_20180206_ph_kls02_0042': {'kind': 'event', 'event': 'a Falcon Heavy liftoff, Feb 2018 (archive)', 'words': ['launch', 'launches'], 'real_subject': 'launch'},
 'nasa_iss073e0735314': {'kind': 'event', 'event': 'a Dragon cargo ship near the space station (archive)', 'words': ['cargo'], 'real_subject': 'capsule'},
 'nasa_2010_11_24_maf_aerials_city_8x10': {'kind': 'event', 'event': 'the Michoud rocket factory, Louisiana (archive)', 'words': ['louisiana'], 'real_subject': 'factory'},
})

# company-level pictures: any paragraph that says SpaceX may use them, but only after the specific scenes for its words are used up (assign_scenes.py)
for _b in ('spacex_pad_dawn', 'rocket_factory_floor', 'launch_control', 'investors_table', 'falcon9_pad_day_v2', 'mission_control', 'sky_satellites', 'satellites_deploy', 'world_map_arcs', 'sunrise_earth', 'stages_separate_v2', 'launch_night'):
    SCENE_TAGS[_b]['words'] = list(SCENE_TAGS[_b]['words']) + ['spacex']; SCENE_TAGS[_b]['broad'] = True

# ---- date and plan rules (fact r41, Albert 20 Dec 2026): a scene is drawn only once its subject existed, and a finished thing is never drawn under a plan ----
SCENE_TAGS.update({
 'terafab_survey_site': _ev('a survey-stake construction plot (Terafab plan)', 'terafab', 'texas', 'site'),
 'louisiana_marsh_stakes': _ev('an empty marsh with survey stakes', 'louisiana', 'spaceport'),
 'falcon1_lonely_pad': _ev('a lone Falcon 1 pad on the atoll', 'falcon 1', 'falcon one', 'atoll', 'first rocket', 'failed'),
})
SCENE_TAGS.update({
 'starbase_aerial': _ev('an aerial of a rocket factory site', 'spacex', 'starship', 'factory', 'spaceport'),
 'satellite_factory': _ev('a satellite factory hall', 'spacex', 'satellites', 'starlink', 'building'),
 'earth_night_lights': _ev('the Earth at night with a network', 'spacex', 'starlink', 'subscribers', 'global', 'world'),
 'ground_station_dishes': _ev('ground-station dishes', 'spacex', 'starlink', 'spectrum', 'airwaves', 'network'),
 'storm_over_pad': _ev('a storm over a launch pad', 'wrong', 'risk', 'softer', 'spots', 'weaker', 'fell', 'losses'),
 'two_towers_bridge': _ev('two towers joined by a bridge (a combination)', 'combining', 'combine', 'committee', 'merger', 'board'),
 'broken_bridge_gap': _ev('two towers, the bridge unfinished', 'unable', 'dissolved', 'unable to reach', 'two sides'),
 'solar_field_power': _ev('a solar field and power lines', 'power', 'energy', 'gigawatts', 'gigawatt', 'electricity'),
 'archive_shelves': _ev('an archive of filings', 'filings', 'filing', 'sources', 'source', 'dated'),
 'rocket_night_hangar': _ev('a rocket in a night hangar', 'spacex', 'rocket', 'rockets', 'launches'),
})
SCENE_TAGS['nasa_signing']['words'] = ['nasa signed', 'signed', 'contract']
SCENE_TAGS['nasa_table']['words'] = ['nasa', 'milestone', 'milestones']
SCENE_TAGS['landing_ship']['words'] = ['drone ship', 'ship landing', 'landing ship']
SCENE_TAGS['station_earth']['words'] = ['station', 'orbit', 'earth']
FROM = {'starbase_aerial': 2023, 'satellite_factory': 2019, 'earth_night_lights': 2019, 'ground_station_dishes': 2019, 'solar_field_power': 2023, 'dragon_a': 2010, 'dragon_b': 2010, 'dragon_capsule_orbit': 2010, 'dragon_docked': 2012, 'station_earth': 2012,
        'orbit_satellite_v2': 2019, 'satellites_deploy': 2019, 'sky_satellites': 2019, 'starlink_stack': 2019,
        'booster_landing': 2015, 'landing_ship': 2016, 'stages_separate_v2': 2010, 'falcon9_pad_day_v2': 2010,
        'catch_tower': 2024, 'starship_launch_v2': 2023, 'rocket_engines': 2023, 'starship_pad': 2023,
        'dish_roof_close': 2020, 'dish_rooftops_v2': 2020, 'field_camp_dish': 2020, 'remote_home_dish': 2020, 'phone_in_sky': 2020,
        'ship_dish_sea': 2022, 'cruise_ship_dish': 2022, 'airliner_clouds': 2022, 'airliner_cabin_wifi': 2022, 'world_map_arcs': 2019,
        'gpu_racks': 2023, 'datacentre_dusk': 2023, 'data_centre_hall': 2023, 'datacentre_build': 2023, 'ai_lab_screens': 2023,
        'moon_surface_lander': 2026, 'moon_lander': 2026, 'chip_cleanroom': 2026, 'chip_wafers': 2026, 'texas_prairie_site': 2026,
        'texas_fab_site': 2026, 'louisiana_coast': 2026, 'power_pylons': 2023, 'tesla_factory': 2003, 'car_factory': 2003}
DONE_ONLY = {'dragon_docked', 'dragon_capsule_orbit', 'moon_surface_lander', 'moon_lander', 'louisiana_coast', 'catch_tower', 'chip_cleanroom',
             'chip_wafers', 'texas_prairie_site', 'texas_fab_site', 'landing_ship', 'booster_landing', 'starship_pad', 'starship_launch_v2', 'rocket_engines', 'nasa_signing'}
for _s, _t in SCENE_TAGS.items():
    if _t.get('kind') == 'event':
        _t['from'] = FROM.get(_s, 2002); _t['state'] = 'done' if _s in DONE_ONLY else ('plan' if _s in ('louisiana_site', 'terafab_survey_site', 'louisiana_marsh_stakes') else 'either')
# 'done' = a finished thing, never under a plan paragraph; 'plan' = a construction site or survey plot; 'either' = general.
# PARA_YEARS: the year each spoken paragraph (index in the script, hook = 0-3) is about, from the script's own dates.
PARA_YEARS = {**{i: 2026 for i in range(0, 6)}, 1: 2006, 6: 2002, 7: 2002, 8: 2006, 9: 2006, 10: 2006, 11: 2008, 12: 2007, 13: 2007, 14: 2008, 15: 2008,
              16: 2008, 17: 2008, 18: 2008, 19: 2012, 20: 2015, 21: 2017, 22: 2019, 23: 2020, 24: 2023, 25: 2025, 26: 2025, 27: 2025, 28: 2025, 29: 2025,
              **{i: 2026 for i in range(30, 59)}, 59: 2027, 60: 2027, 61: 2026}
# paragraphs about a plan or an order, not a finished thing: Moon contract (46), Starship plans (47), Louisiana (48), Terafab and data centres being built (49),
# the 2006 agreement to develop (9, 10), the 2027 purchases (60)
PARA_PLAN = {9, 10, 46, 47, 48, 49, 60}
for _b in ('starbase_aerial', 'satellite_factory', 'earth_night_lights', 'ground_station_dishes', 'rocket_night_hangar'):
    SCENE_TAGS[_b]['broad'] = True
