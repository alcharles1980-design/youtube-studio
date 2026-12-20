"""R17 (Albert, 20 Dec 2026): every chart and panel sits ON a relevant picture, never on a bare grid. backdrop(name, mode) returns the 1920x1080 scene
chosen for that chart/panel (SCENE_MAP; the scene files are backgrounds/<scene>.jpg, drawn by background_prompts.py), cropped inside the drawn frame line,
then washed (charts: blurred, paper-tinted so ink text reads) or dimmed (panels: cards are opaque, so the scene stays strong)."""
import pathlib, hashlib
from PIL import Image, ImageFilter
HERE = pathlib.Path(__file__).resolve().parent
PAPER = (247, 245, 240)
SCENE_MAP = {
 # charts
 'cots': 'nasa_table', 'starlink_sales': 'dish_roof_close', 'starlink_profit': 'ship_dish_sea', 'rocket_sales': 'factory_cranes', 'twotwentyfive': 'rocket_engines',
 'group_sales': 'ledger_stack', 'ai_vs_starlink': 'gpu_racks', 'attempts': 'sea_debris_dark_v2', 'backlog': 'cash_stacks', 'calendar': 'calendar_desk',
 'cash': 'vault_door', 'compute': 'datacentre_dusk', 'customer_b': 'deal_table', 'doc': 'filings_desk', 'gap': 'hourglass_coins', 'good': 'sunrise_earth',
 'ipo': 'exchange_hall', 'launches': 'launch_night', 'lead_risk': 'boardroom_empty', 'nine': 'blueprints_desk', 'opsnine': 'balance_scale', 'orbit_plan': 'orbit_satellite_v2',
 'pfaa': 'rocket_high_sky_v2', 'pnoteone': 'incorporation_desk', 'payers': 'stepping_stones', 'payslip': 'payslip_desk', 'perdollar': 'car_factory', 'qthree': 'spaceport_coast',
 'qthreeseg': 'mission_control', 'reasons': 'gpu_racks', 'reuse': 'booster_landing', 'revsub': 'phone_valley', 'vote_pie': 'bell_podium', 'words': 'open_book_desk',
 # panels
 'aheadten': 'hourglass_coins', 'ai_sources': 'datacentre_dusk', 'aifirst': 'gpu_racks', 'airtwo': 'radio_tower_field', 'aisank': 'power_pylons', 'alone': 'boardroom_empty',
 'anthropic': 'gpu_racks', 'appol': 'cash_stacks', 'ask': 'sunrise_earth', 'backlog_def': 'ledger_stack', 'balance': 'balance_scale', 'berth': 'station_earth',
 'bonds': 'bond_certificates', 'bondsheld': 'bond_certificates', 'bothcash': 'cash_stacks', 'bridge': 'bond_certificates', 'build_def': 'factory_cranes', 'buyers': 'exchange_hall',
 'cagr': 'ledger_stack', 'cantcover': 'hourglass_coins', 'cargo': 'dragon_docked', 'carried': 'stepping_stones', 'carry': 'satellites_deploy', 'cash_more': 'cash_stacks',
 'cashin': 'cash_stacks', 'cashnote': 'ledger_stack', 'cents': 'car_factory', 'committee': 'deal_table', 'constellation': 'sky_satellites', 'custb': 'deal_table',
 'customers': 'ship_dish_sea', 'dissolved': 'deal_table', 'dissq': 'boardroom_empty', 'edu': 'open_book_desk', 'fonea': 'atoll_rocket_dusk_v4', 'flight': 'catch_tower',
 'founded': 'incorporation_desk', 'founders': 'piggy_bank_table', 'fromhere': 'ledger_stack', 'gapten': 'hourglass_coins', 'grew': 'cash_stacks', 'growth': 'dish_roof_close',
 'gw': 'power_pylons', 'hardest': 'open_book_desk', 'incr': 'nasa_table', 'lthirtyfive': 'launch_night', 'landed': 'booster_landing', 'landing': 'booster_landing',
 'launch_share': 'world_map_arcs', 'leadthree': 'sky_satellites', 'lease': 'datacentre_dusk', 'lockup': 'padlocked_certificates', 'louisiana': 'louisiana_coast', 'merge': 'deal_table',
 'nasasix': 'nasa_table', 'notsame': 'balance_scale', 'onethird': 'deal_table', 'onlystar': 'dish_roof_close', 'opdef': 'ship_dish_sea', 'orbitq': 'orbit_satellite_v2',
 'payhow': 'milestone_path', 'payrest': 'dish_roof_close', 'paysfour': 'sunrise_earth', 'pile': 'vault_door', 'priv': 'rocket_high_sky_v2', 'prosp_flow': 'prospectus_page',
 'prospectus': 'prospectus_page', 'pulling': 'factory_cranes', 'purpose': 'nasa_table', 'quarters': 'ledger_stack', 'reading': 'balance_scale', 'recast': 'prospectus_page',
 'regd': 'filings_desk', 'rentout': 'gpu_racks', 'reuse_how': 'booster_landing', 'salestwo': 'car_factory', 'salesthree': 'mission_control', 'sec': 'filings_desk',
 'shares': 'exchange_hall', 'shotq': 'open_book_desk', 'shotwell': 'payslip_desk', 'shrink': 'hourglass_coins', 'starl': 'dish_roof_close', 'starlink_what': 'satellites_deploy',
 'starshield': 'field_camp_dish', 'starship': 'starship_launch_v2', 'start': 'incorporation_desk', 'steady': 'dragon_docked', 'steps': 'milestone_path', 'struggle': 'payslip_desk',
 'sub_vs_launch': 'dish_roof_close', 'tbl': 'mission_control', 'terafab': 'texas_fab_site', 'thennow': 'ledger_stack', 'three': 'spacex_pad_dawn', 'three_builds': 'rocket_engines',
 'three_q': 'boardroom_empty', 'three_reasons': 'gpu_racks', 'timesfoursix': 'cash_stacks', 'tlsix': 'map_pacific', 'tl_starlink': 'sky_satellites', 'trytwo': 'rocket_high_sky_v2',
 'trythree': 'stages_separate_v2', 'twice': 'gpu_racks', 'two_veh': 'dragon_capsule_orbit', 'tx': 'map_texas', 'use_of': 'texas_fab_site', 'vthree': 'sky_satellites', 'wages': 'payslip_desk',
 'watchthree': 'calendar_desk', 'who': 'open_book_desk', 'whonext': 'sunrise_earth', 'whopays': 'balance_scale', 'yearly': 'gpu_racks', 'sales3b': 'mission_control',
 'fnfirst': 'falcon9_pad_day_v2', 'nextfour': 'sunrise_earth', 'rest': 'stepping_stones', 'silicon': 'exchange_hall',
 'doc0': 'incorporation_desk', 'doc1': 'risk_page', 'doc2': 'nasa_table', 'doc3': 'booster_landing', 'doc4': 'deal_table', 'doc5': 'boardroom_empty',
 'carry2': 'satellites_deploy', 'roll': 'rocket_high_sky_v2', 'sep': 'stages_separate_v2', 'tally': 'sea_debris_dark_v2', 'three_years': 'sky_satellites', 'prospectus2': 'prospectus_page',
}
CROPS = [(0.05, 0.05, 0.95, 0.95), (0.05, 0.12, 0.80, 0.92), (0.20, 0.05, 0.95, 0.82), (0.10, 0.10, 0.90, 0.88), (0.05, 0.20, 0.70, 0.95), (0.30, 0.08, 0.95, 0.90)]
def scene_for(name): return SCENE_MAP.get(name, 'filings_desk')
def _h(name): return int(hashlib.md5(name.encode()).hexdigest()[:6], 16)
def backdrop(name, mode='wash'):
    """-> 1920x1080 RGB. mode 'wash' (charts: blurred, paper at 60%), 'dim' (panels: scene stays strong), 'dimdeep' (dark theme)."""
    key = scene_for(name); src = Image.open(HERE / 'backgrounds' / f'{key}.jpg').convert('RGB'); W, H = src.size
    fx0, fy0, fx1, fy1 = CROPS[_h(name) % len(CROPS)]
    c = src.crop((int(W * fx0), int(H * fy0), int(W * fx1), int(H * fy1)))
    # cover-fit
    k = max(1920 / c.width, 1080 / c.height); c = c.resize((round(c.width * k), round(c.height * k)), Image.LANCZOS)
    l, t = (c.width - 1920) // 2, (c.height - 1080) // 2; im = c.crop((l, t, l + 1920, t + 1080))
    if mode == 'wash':
        im = im.filter(ImageFilter.GaussianBlur(5)); im = Image.blend(im, Image.new('RGB', im.size, PAPER), 0.62)
    elif mode == 'dim': im = Image.blend(im, Image.new('RGB', im.size, (10, 10, 10)), 0.28)
    else: im = Image.blend(im, Image.new('RGB', im.size, (6, 6, 6)), 0.55)
    return im
