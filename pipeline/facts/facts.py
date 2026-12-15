#!/usr/bin/env python3
"""Facts from primary sources, pulled by us, saved so they can be checked again (14 Dec 2026; channel/VALUE.md,
data/SOURCES.md). Every pull writes a CSV and a manifest (where it came from, when, a checksum) into the video's
research/data/ folder and prints rows ready for claims.yaml. No keys are needed for any source here.

usage:
  python3 pipeline/facts/facts.py company TICKER [--out content/<folder>] [--years 10]
        A US-listed company's yearly figures from its own filings (SEC EDGAR, the XBRL "company facts"): revenue, profit,
        assets, cash, debt, shares, research spending, dividends, buybacks. Each figure carries its fiscal year end,
        the form and the filing it came from.
  python3 pipeline/facts/facts.py series treasury:debt [--out ...]      US federal debt, daily (Treasury Fiscal Data)
  python3 pipeline/facts/facts.py series bls:CUUR0000SA0 [--out ...]    a Bureau of Labor Statistics series (CPI shown)
  python3 pipeline/facts/facts.py series fred:FEDFUNDS [--out ...]      a FRED series: for finding and checking; read
                                                                         data/SOURCES.md before showing one on screen
  python3 pipeline/facts/facts.py keep FILE --out content/<folder> --as research_lab|video_study --source "..." [--url ...] [--replace]
        Keep a result of OUR OWN research with a manifest (Albert, 14 Dec 2026: lab results and research run for a
        video may be used). research_lab: the source names the lab's experiment and its verdict ("EXP-0261, class A:
        ..."); a result the lab has not graded needs "not graded (Albert yes YYYY-MM-DD)". video_study: the video's research/study.md must already hold the question
        and method, dated before the result. A kept result is never overwritten without --replace.
  python3 pipeline/facts/facts.py check content/<folder>                every saved pull still matches its manifest
  python3 pipeline/facts/facts.py selftest                              the parser against a saved sample (no network)

Without --out the files go to ./facts_out/. The rows printed are a start: the source-researcher still reads the filing
for anything the script will say (a tagged figure can be restated, or mean something narrower than its label).
SEC asks automated tools to name themselves with a contact address: set SEC_USER_AGENT, or sec_user_agent in data/sources.yaml."""
import csv, datetime, gzip, hashlib, io, json, os, pathlib, signal, sys, time, urllib.request
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / 'scripts')); import clock  # the repo's one clock (US Eastern), scripts/clock.py

if hasattr(signal, 'SIGPIPE'): signal.signal(signal.SIGPIPE, signal.SIG_DFL)     # `| head` must not end in a traceback

REPO = pathlib.Path(__file__).resolve().parents[2]
TOOL = 'pipeline/facts/facts.py v1'
# label -> (taxonomy, [tags in order of preference], unit, kind): kind 'year' = over a fiscal year, 'point' = on a date
CONCEPTS = {
    'Revenue': ('us-gaap', ['RevenueFromContractWithCustomerExcludingAssessedTax', 'Revenues', 'SalesRevenueNet', 'RevenueFromContractWithCustomerIncludingAssessedTax'], 'USD', 'year'),
    'Net income': ('us-gaap', ['NetIncomeLoss', 'ProfitLoss'], 'USD', 'year'),
    'Operating income': ('us-gaap', ['OperatingIncomeLoss'], 'USD', 'year'),
    'Research and development': ('us-gaap', ['ResearchAndDevelopmentExpense'], 'USD', 'year'),
    'Dividends paid': ('us-gaap', ['PaymentsOfDividends', 'PaymentsOfDividendsCommonStock'], 'USD', 'year'),
    'Share buybacks': ('us-gaap', ['PaymentsForRepurchaseOfCommonStock'], 'USD', 'year'),
    'Earnings per share, diluted': ('us-gaap', ['EarningsPerShareDiluted'], 'USD/shares', 'year'),
    'Total assets': ('us-gaap', ['Assets'], 'USD', 'point'),
    'Total liabilities': ('us-gaap', ['Liabilities'], 'USD', 'point'),
    "Shareholders' equity": ('us-gaap', ['StockholdersEquity', 'StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest'], 'USD', 'point'),
    'Cash and equivalents': ('us-gaap', ['CashAndCashEquivalentsAtCarryingValue'], 'USD', 'point'),
    'Long-term debt': ('us-gaap', ['LongTermDebt', 'LongTermDebtNoncurrent'], 'USD', 'point'),
    'Shares outstanding': ('dei', ['EntityCommonStockSharesOutstanding'], 'shares', 'point'),
    'Market value held by the public': ('dei', ['EntityPublicFloat'], 'USD', 'point'),
}
# Sales only: a company can file its whole sales under one of these tags and a part of them under another, so the series
# is the one with the LARGEST figure in the newest year. Every other label keeps its order of preference, because there
# the larger figure means something else (ProfitLoss and the wider equity tag include what belongs to minority owners;
# sales "including assessed tax" include excise taxes). Second fresh review, 14 Dec 2026.
BROADEST = {'Revenue': ['RevenueFromContractWithCustomerExcludingAssessedTax', 'Revenues', 'SalesRevenueNet']}
# Tags that mean something else by definition: used only when the standard tag is absent from the newest year, and never
# joined onto another tag's series, however close the figures are.
FALLBACK_ONLY = {'ProfitLoss': "it also counts minority owners' share of the profit", 'StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest': "it also counts minority owners' share",
                 'RevenueFromContractWithCustomerIncludingAssessedTax': 'it counts excise and sales taxes as sales', 'LongTermDebtNoncurrent': 'it leaves out the part due within a year'}
MEANS = {'Revenue': 'the larger is the total; the other is a part of it, or counts taxes differently',
         'Net income': "the series is the profit that belongs to the company's shareholders; the other figure also counts minority owners' share",
         "Shareholders' equity": "the series is what belongs to the company's shareholders; the other figure also counts minority owners' share"}


def user_agent():
    ua = os.environ.get('SEC_USER_AGENT')
    if not ua:
        try:
            import yaml
            ua = (yaml.safe_load((REPO / 'data/sources.yaml').read_text()) or {}).get('sec_user_agent')
        except Exception: ua = None
    return ua or 'Capital Unwrapped research contact@example.com'


def get(url, tries=3):
    req = urllib.request.Request(url, headers={'User-Agent': user_agent(), 'Accept-Encoding': 'gzip'})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                raw = r.read()
                return gzip.decompress(raw) if r.headers.get('Content-Encoding') == 'gzip' else raw
        except Exception as e:
            if i == tries - 1: sys.exit(f'facts: could not read {url}: {type(e).__name__}: {str(e)[:120]}')
            time.sleep(1.5 * (i + 1))


def tag_rows(facts, label, tag):
    """One tag's yearly rows: {period_end: row}, each year taken from the newest filing that reports it."""
    tax, _, unit, kind = CONCEPTS[label]; best = {}
    for e in ((facts.get('facts', {}).get(tax, {}).get(tag, {}) or {}).get('units', {}) or {}).get(unit, []):
        if e.get('form') not in ('10-K', '10-K/A', '20-F', '20-F/A', '40-F'): continue
        end = e.get('end')
        if not end or e.get('val') is None: continue
        if kind == 'year':
            if not e.get('start'): continue
            days = (datetime.date.fromisoformat(end) - datetime.date.fromisoformat(e['start'])).days
            if not 340 <= days <= 380: continue          # a quarter or a stub period is never a year
        cand = dict(label=label, tag=f'{tax}:{tag}', period_end=end, value=e['val'], unit=unit, form=e['form'], filed=e.get('filed', ''), accession=e.get('accn', ''))
        if end not in best or cand['filed'] > best[end]['filed']: best[end] = cand
    return best


def yearly(facts, label, notes=None):
    """-> one row per fiscal year end for a concept, from ONE tag. Sales: the tag with the largest figure in the newest year
    (BROADEST). Everything else: the first tag in the order of preference that the company uses in its newest year.
    Two tags are never mixed in a series unless they give the same figure (within 1%) in every year they share."""
    notes = notes if notes is not None else []
    tags, unit = CONCEPTS[label][1], CONCEPTS[label][2]
    by = {t: tag_rows(facts, label, t) for t in tags}; by = {t: r for t, r in by.items() if r}
    if not by: return []
    newest = max(max(r) for r in by.values())
    live = [t for t in tags if t in by and newest in by[t]]                              # in order of preference
    pool = [t for t in live if t in BROADEST.get(label, [])]
    main = max(pool, key=lambda t: (abs(by[t][newest]['value']), -tags.index(t))) if pool else live[0]
    for t in live:                                                                       # two different figures for one year: say so
        a, b = by[main][newest]['value'], by[t][newest]['value']
        if t != main and abs(a - b) > 0.01 * max(abs(a), 1e-9):
            notes.append(f"{label}: for {newest} the company files {money(a, unit)} under {main} (used here) and {money(b, unit)} under {t}: "
                         + MEANS.get(label, 'they measure different things') + '. Check the one the script means against the filing')
    if main in FALLBACK_ONLY: notes.append(f"{label}: the company does not file the standard tag for {newest}; the series uses {main} instead ({FALLBACK_ONLY[main]}). Read the filing before using it")
    series = dict(by[main])
    for t in tags:
        if t == main or t not in by: continue
        extra = {k: v for k, v in by[t].items() if k not in series}
        if not extra: continue
        shared = [k for k in by[t] if k in series]
        if t in FALLBACK_ONLY or main in FALLBACK_ONLY:
            notes.append(f"{label}: {len(extra)} more year(s) exist under the tag {t} but are NOT joined: {FALLBACK_ONLY.get(t) or FALLBACK_ONLY[main]}, so the two are different measures. Read the filings")
        elif shared and all(abs(by[t][k]['value'] - series[k]['value']) <= 0.01 * max(abs(series[k]['value']), 1e-9) for k in shared):
            series.update(extra); notes.append(f"{label}: {len(extra)} older year(s) come from the tag {t}, which gives the same figure as {main} in the {len(shared)} year(s) they share")
        else:
            notes.append(f"{label}: {len(extra)} more year(s) exist under the tag {t} but are NOT joined: it "
                         + ('differs from ' + main + ' in the years they share (it measures something else)' if shared else 'shares no year with ' + main + ', so nothing shows they measure the same thing') + '. Read the filings')
    return [series[k] for k in sorted(series)]


def company_rows(facts, years=10, notes=None):
    cik = int(facts.get('cik', 0)); out = []; notes = notes if notes is not None else []
    # the company's fiscal year ends, from every yearly series that has them: one tag stopping early (a bank that no longer
    # files a sales tag from our list) must not cut the balance sheet or the window short (third review, 14 Dec 2026)
    fy_ends = {r['period_end'] for label in ('Revenue', 'Net income', 'Operating income') for r in yearly(facts, label)}
    every = [r['period_end'] for label in CONCEPTS for r in yearly(facts, label)]
    if not every: return out
    ref = datetime.date.fromisoformat(max(fy_ends or every))
    recent = lambda r: (ref - datetime.date.fromisoformat(r['period_end'])).days < years * 365.25 - 30     # the last N fiscal YEARS (a 52/53-week year moves its end by days)
    for label in CONCEPTS:
        rows = yearly(facts, label, notes)
        if CONCEPTS[label][3] == 'point' and label not in ('Shares outstanding', 'Market value held by the public'):
            rows = [r for r in rows if r['period_end'] in fy_ends] or rows        # balance-sheet figures at fiscal year ends only
        if rows and not any(recent(r) for r in rows): notes.append(f"{label}: not filed in the last {years} years (its last figure is for {rows[-1]['period_end']}): the company no longer uses this tag. Read the filings")
        rows = [r for r in rows if recent(r)]
        holes = [(a['period_end'], b['period_end']) for a, b in zip(rows, rows[1:])
                 if (datetime.date.fromisoformat(b['period_end']) - datetime.date.fromisoformat(a['period_end'])).days > 400]
        if holes: notes.append(f"{label}: the series has a GAP: no yearly figure between " + ', '.join(f'{a} and {b}' for a, b in holes) + ' under this tag in any annual filing. Read the filings for the missing year(s)')
        for r in rows:
            r = dict(r)
            r['url'] = f"https://www.sec.gov/Archives/edgar/data/{cik}/{r['accession'].replace('-', '')}/" if r['accession'] else ''
            out.append(r)
    return out


def save(out_dir, name, header, rows, source, url, licence, may_show):
    d = pathlib.Path(out_dir) / 'research' / 'data'; d.mkdir(parents=True, exist_ok=True)
    buf = io.StringIO(); w = csv.DictWriter(buf, fieldnames=header, lineterminator='\n', extrasaction='ignore'); w.writeheader(); w.writerows(rows)
    text = buf.getvalue(); f = d / f'{name}.csv'; f.write_text(text)
    man = dict(file=f.name, source=source, url=url, retrieved_utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
               rows=len(rows), sha256=hashlib.sha256(text.encode()).hexdigest(), tool=TOOL, licence=licence, may_show_on_screen=may_show)
    (d / f'{name}.manifest.json').write_text(json.dumps(man, indent=2) + '\n')
    return f, man


def money(v, unit):
    if unit != 'USD': return f'{v:,.2f}' if isinstance(v, float) and abs(v) < 1000 else f'{v:,.0f}'
    a = abs(v)
    return f'${v / 1e12:.2f} trillion' if a >= 1e12 else f'${v / 1e9:.1f} billion' if a >= 1e9 else f'${v / 1e6:.1f} million' if a >= 1e6 else f'${v:,.0f}'


def cmd_company(ticker, out_dir, years):
    tick = json.loads(get('https://www.sec.gov/files/company_tickers.json'))
    hit = next((v for v in tick.values() if v['ticker'].upper() == ticker.upper().replace('.', '-')), None)
    if not hit: sys.exit(f'facts: no SEC registrant with the ticker {ticker} (a foreign or private company files differently: read its own reports)')
    cik = int(hit['cik_str']); url = f'https://data.sec.gov/api/xbrl/companyfacts/CIK{cik:010d}.json'
    facts = json.loads(get(url)); notes = []; rows = company_rows(facts, years, notes)
    if not any(r['label'] in ('Revenue', 'Net income', 'Total assets') for r in rows):
        sys.exit(f'facts: {hit["title"]} has no yearly figures under the US accounting tags on EDGAR under this registration (a foreign company reporting under IFRS, a newly formed holding company whose history is filed under its predecessor, or an older filer): read its own annual report')
    name = f'edgar_{ticker.upper().replace(".", "-")}'
    f, man = save(out_dir, name, ['label', 'period_end', 'value', 'unit', 'form', 'filed', 'accession', 'tag', 'url'], rows,
                  f'SEC EDGAR company facts: {facts.get("entityName", hit["title"])} (CIK {cik})', url,
                  'Public filing content: free to access and reuse (SEC webmaster FAQ, read 14 Dec 2026)', 'yes, with the filing named')
    print(f'{facts.get("entityName", hit["title"])}: {len(rows)} figures saved to {f} (+ manifest)\n')
    by = {}
    for r in rows: by.setdefault(r['label'], []).append(r)
    for label, rs in by.items():
        first, last = rs[0], rs[-1]
        note = '  NOT adjusted for share splits, and a company with several share classes may show one class only: read the cover page; never compare across years as it stands' if label in ('Earnings per share, diluted', 'Shares outstanding') else ''
        newest = max(r['period_end'] for r in rows if r['label'] in ('Revenue', 'Net income', 'Total assets'))
        if last['period_end'][:4] < newest[:4] and label not in ('Market value held by the public', ): note += f"  STOPS in {last['period_end'][:4]}: the company no longer uses this tag; read the filing"
        
        print(f"  {label:34} {first['period_end'][:4]}: {money(first['value'], first['unit']):>18}   ->   {last['period_end']}: {money(last['value'], last['unit']):>18}   ({len(rs)} years, {last['form']} filed {last['filed']}){note}")
    for n in dict.fromkeys(notes): print(f'  NOTE {n}')
    print('\nEach series comes from one tag (sales: the largest the company files for its newest year; everything else: the standard tag). A tag can still mean something narrower than its label: compare one year with the filing\'s own statements before using a series.')
    print('\nRows for claims.yaml (edit "says" to the script\'s exact words; read the filing before the script says it):')
    n = 0
    for label in ('Revenue', 'Net income'):
        rs = by.get(label, [])
        for r in (rs[:1] + rs[-1:] if len(rs) > 1 else rs):
            n += 1
            print(f"  - id: e{n:02d}\n    says: []                      # e.g. \"{money(r['value'], r['unit']).replace('$', '').strip()} dollars\"\n    value: {r['value']}\n    unit: {r['unit']}\n    as_of: {r['period_end']}\n"
                  f"    source: \"{facts.get('entityName', hit['title'])}: {label.lower()} for the fiscal year ended {r['period_end']}, as reported in its {r['form']} filed {r['filed']} ({r['tag']})\"\n    url: {r['url']}\n"
                  f"    kind: primary\n    retrieved: {clock.today().isoformat()}\n    saved: research/data/{f.name}")
    rev = by.get('Revenue', [])
    if len(rev) > 1 and rev[0]['tag'] != rev[-1]['tag']: print('  (no sums of our own are suggested: the first and last revenue years come from different tags)')
    if len(rev) > 1 and rev[0]['tag'] == rev[-1]['tag']:
        span = int(rev[-1]['period_end'][:4]) - int(rev[0]['period_end'][:4]); mult = rev[-1]['value'] / rev[0]['value'] if rev[0]['value'] else 0
        if span > 0 and mult > 0:
            print(f"  - id: o01                       # our own arithmetic: revenue multiplied {mult:.1f} times in {span} years\n    says: []\n    kind: own\n    calc: \"e02 / e01\"\n    value: {mult:.1f}\n    tolerance: 0.06"
                  f"\n  - id: o02                       # our own arithmetic: the yearly growth rate that gives\n    says: []\n    kind: own\n    calc: \"(e02 / e01) ** (1 / {span}) - 1\"\n    value: {mult ** (1 / span) - 1:.3f}\n    tolerance: 0.005")
    return 0


def cmd_series(spec, out_dir):
    src, _, sid = spec.partition(':')
    if src == 'treasury' and sid == 'debt':
        url = 'https://api.fiscaldata.treasury.gov/services/api/fiscal_service/v2/accounting/od/debt_to_penny?fields=record_date,tot_pub_debt_out_amt,debt_held_public_amt,intragov_hold_amt&sort=-record_date&page%5Bsize%5D=10000'
        rows = []; page = 1
        while True:
            j = json.loads(get(url + f'&page%5Bnumber%5D={page}')); rows += j['data']
            if page >= int(j['meta']['total-pages']): break
            page += 1
        rows = [dict(date=r['record_date'], value=r['tot_pub_debt_out_amt'], held_by_public=r['debt_held_public_amt'], intragovernmental=r['intragov_hold_amt']) for r in reversed(rows)]
        f, man = save(out_dir, 'treasury_debt', ['date', 'value', 'held_by_public', 'intragovernmental'], rows, 'US Treasury Fiscal Data: Debt to the Penny', url.split('?')[0],
                      'US government work: public domain', 'yes, with "Source: US Treasury, Debt to the Penny" and the date')
    elif src == 'bls' and sid:
        url = f'https://api.bls.gov/publicAPI/v2/timeseries/data/{sid}'
        key = os.environ.get('BLS_API_KEY'); this = datetime.date.today().year; span = 19 if key else 9      # BLS serves 20 years a call with a key, 10 without
        body = dict(seriesid=[sid], startyear=str(this - span), endyear=str(this), **({'registrationkey': key} if key else {}))
        req = urllib.request.Request('https://api.bls.gov/publicAPI/v2/timeseries/data/', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json', 'User-Agent': user_agent()})
        try:
            with urllib.request.urlopen(req, timeout=60) as r: j = json.loads(r.read())
        except Exception as e: sys.exit(f'facts: could not read the BLS: {type(e).__name__}: {str(e)[:120]}')
        print(f'BLS: asking for {this - span}-{this} ({"with" if key else "without"} a key: {span + 1} years a call). Older years need more calls; this pull does NOT hold the whole history.')
        if j.get('status') != 'REQUEST_SUCCEEDED' or not j['Results']['series'][0]['data']: sys.exit(f'facts: BLS returned nothing for {sid}: {str(j.get("message"))[:160]}')
        rows = [dict(date=f"{d['year']}-{d['period'][1:]}" if d['period'].startswith('M') else f"{d['year']}-{d['period']}", value=d['value']) for d in reversed(j['Results']['series'][0]['data'])]
        f, man = save(out_dir, f'bls_{sid}', ['date', 'value'], rows, f'US Bureau of Labor Statistics series {sid}', url, 'US government work: public domain',
                      'yes, with "Source: US Bureau of Labor Statistics" and the series name')
    elif src == 'fred' and sid:
        url = f'https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}'
        text = get(url).decode()
        rows = [dict(date=a, value=b) for a, b in (l.split(',')[:2] for l in text.strip().splitlines()[1:]) if b not in ('', '.')]
        if not rows: sys.exit(f'facts: FRED returned nothing for {sid}')
        f, man = save(out_dir, f'fred_{sid}', ['date', 'value'], rows, f'FRED series {sid} (Federal Reserve Bank of St. Louis)', f'https://fred.stlouisfed.org/series/{sid}',
                      'FRED terms: some series belong to third parties and need their owner\'s permission for anything but personal use; commercial use needs credit to FRED and to the original source',
                      'NOT until the series page has been read: only a series marked public domain, credited to FRED and its original source; better, pull it from the agency that makes it')
        print('NOTE: read data/SOURCES.md (FRED) before any FRED series goes on screen.')
    else: sys.exit('facts: series is one of treasury:debt, bls:<series id>, fred:<series id>')
    print(f'{man["source"]}: {man["rows"]} rows, {rows[0]["date"]} to {rows[-1]["date"]}, saved to {f} (+ manifest)\nlatest: {rows[-1]}')
    print(f"\nRow for claims.yaml:\n  - id: e01\n    says: []\n    value: {rows[-1]['value']}\n    as_of: {rows[-1]['date']}\n    source: \"{man['source']}\"\n    url: {man['url']}\n    kind: primary\n    retrieved: {clock.today().isoformat()}\n    saved: research/data/{f.name}")
    return 0


OWN = {'research_lab': ('lab', "Albert's quant research lab (private repo quant-research-lab)"), 'video_study': ('study', 'research run for this video')}


def study_ready(folder):
    """research/study.md holds a question, a method and the day they were written (templates/video_study.md) -> problems."""
    f = pathlib.Path(folder) / 'research' / 'study.md'
    if not f.exists(): return ['research/study.md is missing: copy templates/video_study.md and write the question and the method BEFORE the result']
    import re
    t = f.read_text(); part = lambda n: (re.search(rf'^## {n}\.[^\n]*\n(.*?)(?=^## |\Z)', t, re.M | re.S) or [None, ''])[1]
    bare = lambda x: re.sub(r'[^a-z0-9]', '', x.lower())
    labels = sorted({bare(l) for l in (REPO / 'templates/video_study.md').read_text().splitlines() if bare(l)}, key=len, reverse=True)
    def written(s):                                    # the letters someone added: the template's own lines and labels do not count,
        n = 0                                          # whatever was done to their punctuation or spacing
        for l in (bare(x) for x in s.splitlines()):
            for lab in labels:
                if l.startswith(lab): l = l[len(lab):]; break
            n += len(l)
        return n
    out = []
    if written(part(1)) < 15: out.append('research/study.md part 1 (the question) is empty')
    if written(part(2)) < 20: out.append('research/study.md part 2 (the method) is empty: say what is counted, on what, over which period')
    m = re.search(r'Date[^\n]*:\s*(20\d\d-\d\d-\d\d)', part(3))
    if not m: out.append('research/study.md part 3 has no date: the question and method are written before the result is seen')
    else:
        try:
            if datetime.date.fromisoformat(m.group(1)) > clock.today(): out.append(f'research/study.md part 3 is dated {m.group(1)}, a day that has not come yet')
        except ValueError: out.append(f'research/study.md part 3: {m.group(1)} is not a date')
    return out


def study_print(folder):
    """A checksum of study.md's question, method and date (everything before part 4, the result): kept in the manifest, so
    a question or method rewritten after the result was kept is seen (pipeline/qa/contract_check.py reads it)."""
    f = pathlib.Path(folder) / 'research' / 'study.md'
    return hashlib.sha256(f.read_text().split('\n## 4.')[0].encode()).hexdigest() if f.exists() else ''


def cmd_keep(path, out_dir, as_, source, url='', replace=False):
    src = pathlib.Path(path)
    if src.name.endswith('.manifest.json'): sys.exit('facts keep: a manifest is not a result (the tool writes the manifest itself)')
    if as_ not in OWN: sys.exit('facts keep: --as is research_lab (a result the lab has recorded) or video_study (research run for this video)')
    if not src.is_file() or not src.stat().st_size: sys.exit(f'facts keep: {path} is not a file with something in it')
    if len(source.strip()) < 20: sys.exit('facts keep: --source says in one line what this result is and where it came from (20 letters or more)')
    import re
    if as_ == 'research_lab' and not re.search(r'\bEXP-\d{3,}\b', source): sys.exit('facts keep: a lab result names its experiment in --source (EXP-0261 ...), so it can be found again in the lab\'s register')
    if as_ == 'research_lab' and not re.search(r'\bclass [A-E]\b|\bnot graded \(Albert yes 20\d\d-\d\d-\d\d\)', source):
        sys.exit('facts keep: a lab result carries the lab\'s own verdict in --source: "class A" to "class E". A result the lab has not graded needs Albert\'s yes for this use, written as "not graded (Albert yes YYYY-MM-DD)" (data/SOURCES.md, "Our own research", condition 4)')
    if as_ == 'video_study':
        bad = study_ready(out_dir)
        if bad: sys.exit('facts keep: ' + '; '.join(bad))
    d = pathlib.Path(out_dir) / 'research' / 'data'; d.mkdir(parents=True, exist_ok=True)
    name = f"{OWN[as_][0]}_{re.sub(r'[^A-Za-z0-9._-]+', '-', src.stem)}"; f = d / (name + src.suffix.lower())
    # one kept result per name: a second file would share (and lose) the manifest. Only THIS name's own files count:
    # lab_res.v2.csv is another result, not a version of lab_res.csv (second review pass, 14 Dec 2026)
    mine = [x for x in d.iterdir() if x.is_file() and (x.name == name + '.manifest.json' or (x.stem == name and not x.name.endswith('.manifest.json')))] if d.is_dir() else []
    if mine and not replace: sys.exit(f'facts keep: {", ".join(sorted(x.name for x in mine))} already there: a kept result is never overwritten by accident. Give the new file another name, or add --replace')
    for x in mine: x.unlink()
    data = src.read_bytes(); f.write_bytes(data)
    man = dict(file=f.name, source=source.strip(), source_id=as_, **({'study_sha256': study_print(out_dir)} if as_ == 'video_study' else {}), url=url, retrieved_utc=datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
               rows=data.count(b'\n'), sha256=hashlib.sha256(data).hexdigest(), tool=TOOL + ' keep', licence=f'our own work: {OWN[as_][1]}',
               may_show_on_screen='results and our own charts of results: yes (Albert, 14 Dec 2026). Never the raw licensed price data behind them; never as advice')
    (d / f'{name}.manifest.json').write_text(json.dumps(man, indent=2) + '\n')
    print(f'kept {f} (+ manifest)\n\nRow for claims.yaml (one row for each figure the script says):\n  - id: r01\n    says: []\n    value: \n    kind: own\n    study: "{source.strip()[:80]}"\n'
          f'    method: ""                    # in plain words: what was counted, on what, over which period, how many cases\n    as_of: \n    saved: research/data/{f.name}')
    return 0


def cmd_check(folder):
    d = pathlib.Path(folder) / 'research' / 'data'; bad = n = 0
    for m in sorted(d.glob('*.manifest.json')):
        n += 1
        try:
            man = json.loads(m.read_text())
            if not isinstance(man, dict) or not all(man.get(k) for k in ('file', 'sha256', 'source', 'retrieved_utc')): raise ValueError('fields missing')
        except ValueError as e: print(f'FAIL  {m.name} is not a manifest this tool wrote ({str(e)[:60]}): pull the data again'); bad += 1; continue
        f = d / man['file']
        if pathlib.Path(man['file']).stem != m.name[:-len('.manifest.json')]: print(f'FAIL  {m.name} names another file ({man["file"]}): a manifest vouches only for the pull it was written with'); bad += 1; continue
        if not f.exists(): print(f'FAIL  {man["file"]} is named in its manifest but missing'); bad += 1
        elif hashlib.sha256(f.read_bytes()).hexdigest() != man['sha256']: print(f'FAIL  {man["file"]} was changed after it was pulled (checksum differs): pull it again, never edit a pull'); bad += 1
        else: print(f'PASS  {man["file"]}: {man.get("rows", "?")} rows from {man["source"][:60]}, pulled {man["retrieved_utc"][:10]}')
    for f in sorted(x for x in d.rglob('*') if x.is_file() and not x.name.endswith('.manifest.json')):     # nothing sits in research/data/ unexplained, at any depth
        if f.parent != d: print(f'FAIL  {f.relative_to(d)} sits in a sub-folder: pulls are kept flat in research/data/, each with its manifest'); bad += 1
        elif not (d / (f.stem + '.manifest.json')).exists(): print(f'FAIL  {f.name} has no manifest: where did it come from?'); bad += 1
        else:
            try: named = json.loads((d / (f.stem + '.manifest.json')).read_text()).get('file')
            except (ValueError, AttributeError): named = None
            if named != f.name: print(f'FAIL  {f.name} has no manifest of its own (the one with its name vouches for {named})'); bad += 1
    if not n and not bad: print(f'no saved pulls in {d}')
    return 1 if bad else 0


def cmd_selftest():
    facts = json.loads((REPO / 'tests/fixtures/companyfacts_sample.json').read_text()); rows = company_rows(facts, 10)
    mixed = json.loads((REPO / 'tests/fixtures/companyfacts_mixed.json').read_text())
    by = {}
    for r in rows: by.setdefault(r['label'], []).append(r)
    want = [(len(by['Revenue']), 3, 'three fiscal years of revenue'), (by['Revenue'][-1]['value'], 300, 'the newest filing wins a restated year'),
            (by['Revenue'][0]['tag'], 'us-gaap:SalesRevenueNet', 'an older tag is joined only because it matches the main tag in the year they share'),
            (len(yearly(mixed, 'Revenue')), 2, 'a narrower tag that differs in a shared year is never joined'), (yearly(mixed, 'Revenue')[-1]['value'], 900, 'the broadest tag in the newest year is the series'),
            (by['Revenue'][1]['value'], 200, 'a quarter is never taken for a year'), (len(by['Total assets']), 3, 'balance-sheet figures at fiscal year ends only'),
            (by['Total assets'][-1]['url'], 'https://www.sec.gov/Archives/edgar/data/999999/000099999926000001/', 'the filing link is built from the accession number')]
    n2 = []; m2 = {}
    for r in company_rows(mixed, 2, n2): m2.setdefault(r['label'], []).append(r)
    want += [(yearly(mixed, 'Net income')[-1]['value'], 90, "net income is the shareholders' figure, never the larger one that counts minority owners"),
             (yearly(mixed, "Shareholders' equity")[-1]['value'], 400, "equity is the shareholders' figure, never the larger one"),
             (any('Net income: for 2025-12-31' in x and 'minority' in x for x in n2), True, 'two different profit figures for one year are pointed out'),
             ([r['tag'] for r in yearly(mixed, 'Net income')], ['us-gaap:NetIncomeLoss'] * 2, "an older year under the minority-inclusive tag is never joined onto the shareholders' series"),
             (any('Revenue: for 2025-12-31' in x for x in n2), True, 'two different sales figures for one year are pointed out'),
             ([r['period_end'][:4] for r in m2['Revenue']], ['2024', '2025'], '--years keeps the last N fiscal years'),
             (any('Share buybacks' in x and 'GAP' in x for x in (lambda n3: (company_rows(mixed, 10, n3), n3)[1])([])), True, 'a missing year inside a series is pointed out'),
             ([r['period_end'][:4] for r in company_rows(mixed, 3) if r['label'] == 'Share buybacks'], ['2023', '2025'], 'a series with a gap keeps its real years (the window is in years, not rows)')]
    def co(series):                                                   # an invented company: {tag: [(start or None, end, value), ...]}
        return dict(cik=777777, facts={'us-gaap': {t: dict(units=dict(USD=[dict(**({'start': s} if s else {}), end=e, val=x, form='10-K', filed=f'{int(e[:4]) + 1}-02-01', accn='0000777777-26-000001') for s, e, x in rows])) for t, rows in series.items()}})
    bank = co({'Revenues': [(f'{y}-01-01', f'{y}-12-31', 100 + y) for y in range(2010, 2015)], 'NetIncomeLoss': [(f'{y}-01-01', f'{y}-12-31', y) for y in range(2010, 2026)], 'Assets': [(None, f'{y}-12-31', 10 * y) for y in range(2010, 2026)]})
    nb = []; b = {}
    for r in company_rows(bank, 10, nb): b.setdefault(r['label'], []).append(r)
    wk = co({'Revenues': [(f'{y - 1}-01-{27 + (y % 5)}', f'{y}-01-{26 + (y % 5)}', y) for y in range(2012, 2027)]})          # a year that ends on a different day each January
    want += [([r['period_end'][:4] for r in b['Total assets']][-1], '2025', 'the balance sheet runs to the newest year even when the sales tag stopped earlier'),
             (len(b['Net income']), 10, '--years holds when the sales tag stopped earlier'), ('Revenue' in b, False, 'a series with nothing in the window is left out'),
             (any(x.startswith('Revenue: not filed in the last 10 years') for x in nb), True, 'and the tool says so'),
             (len(company_rows(wk, 10)), 10, 'a 52/53-week fiscal year gives N years, not N + 1')]
    import contextlib, tempfile                                       # keeping a result of our own research (14 Dec 2026)
    with tempfile.TemporaryDirectory() as td, contextlib.redirect_stdout(io.StringIO()):
        td = pathlib.Path(td); res = td / 'summary table.csv'; res.write_text('cases,mean\n1181,1.01\n'); v = td / 'video'; (v / 'research').mkdir(parents=True)
        def tried(*a):
            try: return cmd_keep(*a)
            except SystemExit as e: return str(e)
        no_exp = tried(res, v, 'research_lab', 'the dip-buy rule on the Nasdaq-100 holdout, class A')
        no_class = tried(res, v, 'research_lab', 'quant-research-lab EXP-0261: the dip-buy rule, 2025-26 holdout summary')
        ok_lab = tried(res, v, 'research_lab', 'quant-research-lab EXP-0261, class A: the dip-buy rule, 2025-26 holdout summary')
        ungraded = tried(res, v, 'research_lab', 'quant-research-lab EXP-0100 not graded: an older test of the same rule')
        v2 = td / 'summary table.v2.csv'; v2.write_text('cases,mean\n900,0.80\n'); kept_v2 = tried(v2, v, 'research_lab', 'quant-research-lab EXP-0261, class A: a second table with a longer name')
        redo = tried(res, v, 'research_lab', 'quant-research-lab EXP-0261, class A: the dip-buy rule, 2025-26 holdout summary', '', True)
        v2_left = (v / 'research/data/lab_summary-table.v2.csv').exists() and (v / 'research/data/lab_summary-table.v2.manifest.json').exists()
        res2 = td / 'summary table.json'; res2.write_text('{"cases": 1}')
        again = tried(res2, v, 'research_lab', 'quant-research-lab EXP-0261, class A: another file with the same name')
        fake = td / 'x.manifest.json'; fake.write_text('{}'); as_manifest = tried(fake, v, 'research_lab', 'quant-research-lab EXP-0261, class A: a manifest passed off as a result')
        no_study = tried(res, v, 'video_study', 'how often a company doubled its sales in ten years')
        tmpl = (REPO / 'templates/video_study.md').read_text(); sm = v / 'research' / 'study.md'; sm.write_text(tmpl)
        blank_study = tried(res, v, 'video_study', 'how often a company doubled its sales in ten years')
        q = tmpl.replace('## 1. The question (one sentence a viewer would ask)\n', '## 1. The question (one sentence a viewer would ask)\nHow often did a large company double its sales in ten years?\n').replace('- Date (YYYY-MM-DD):', '- Date (YYYY-MM-DD): 2026-12-14')
        sm.write_text(q); no_method = tried(res, v, 'video_study', 'how often a company doubled its sales in ten years')
        sm.write_text(q.replace('over which period:', 'over which period').replace('row):', 'row)').replace('as "no":', 'as "no"')); no_colons = tried(res, v, 'video_study', 'how often a company doubled its sales in ten years')
        full = q.replace('- What is counted, on what, over which period:', '- What is counted, on what, over which period: companies whose sales at least doubled, 2015 to 2025, from our EDGAR pulls')
        sm.write_text(full.replace('2026-12-14', '2099-01-01')); future = tried(res, v, 'video_study', 'how often a company doubled its sales in ten years')
        sm.write_text(full); ok_study = tried(res, v, 'video_study', 'how often a company doubled its sales in ten years')
        man = json.loads((v / 'research/data/lab_summary-table.manifest.json').read_text()); sman = json.loads((v / 'research/data/study_summary-table.manifest.json').read_text()); chk = cmd_check(v)
    want += [('EXP-' in str(no_exp), True, 'a lab result must name its experiment'), ('class A' in str(no_class), True, "a lab result must carry the lab's verdict"),
             (ok_lab, 0, 'a lab result that names its experiment and its class is kept'), ('already there' in str(again), True, 'a kept result is never overwritten by a second file of the same name'),
             ('not a result' in str(as_manifest), True, 'a manifest cannot be kept as a result'),
             (man.get('source_id'), 'research_lab', 'the manifest says whose research it is'), ('study.md is missing' in str(no_study), True, 'a study for a video needs its study.md first'),
             ('part 1' in str(blank_study) and 'part 2' in str(blank_study), True, 'the untouched study template is not a study'),
             ('part 2' in str(no_method) and 'part 1' not in str(no_method), True, 'a question with no method is not a study (the template\'s own labels do not count)'),
             ('part 2' in str(no_colons), True, 'the template\'s labels with their colons removed are still not a method'),
             ('Albert yes' in str(ungraded), True, "a lab result the lab has not graded needs Albert's yes for that use"),
             ((kept_v2, redo, v2_left), (0, 0, True), '--replace replaces one result and never touches another whose name starts the same'),
             ('not come yet' in str(future), True, 'a study dated in the future is refused'), (ok_study, 0, 'a study with its question, method and date is kept'),
             (len(sman.get('study_sha256', '')), 64, 'the manifest keeps a checksum of the question and method'), (chk, 0, 'kept results pass the same check as every other pull')]
    bad = [f'{why}: got {got!r}, expected {exp!r}' for got, exp, why in want if got != exp]
    print('\n'.join(bad) if bad else f'facts selftest: {len(want)} checks pass'); return 1 if bad else 0


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    out = a[a.index('--out') + 1] if '--out' in a and a.index('--out') + 1 < len(a) else 'facts_out'
    try: years = int(a[a.index('--years') + 1]) if '--years' in a else 10
    except (ValueError, IndexError): sys.exit('facts: --years takes a whole number')
    if a[0] == 'company' and len(a) > 1: return cmd_company(a[1], out, max(1, min(years, 30)))
    if a[0] == 'series' and len(a) > 1: return cmd_series(a[1], out)
    opt = lambda k: a[a.index(k) + 1] if k in a and a.index(k) + 1 < len(a) else ''
    if a[0] == 'keep' and len(a) > 1:
        if not opt('--out') or opt('--out').startswith('--'): sys.exit('facts keep: --out content/<folder> says which video the result belongs to')
        return cmd_keep(a[1], out, opt('--as'), opt('--source'), opt('--url'), '--replace' in a)
    if a[0] == 'check' and len(a) > 1: return cmd_check(a[1])
    if a[0] == 'selftest': return cmd_selftest()
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
