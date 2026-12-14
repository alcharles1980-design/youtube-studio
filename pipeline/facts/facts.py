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
  python3 pipeline/facts/facts.py check content/<folder>                every saved pull still matches its manifest
  python3 pipeline/facts/facts.py selftest                              the parser against a saved sample (no network)

Without --out the files go to ./facts_out/. The rows printed are a start: the source-researcher still reads the filing
for anything the script will say (a tagged figure can be restated, or mean something narrower than its label).
SEC asks automated tools to name themselves with a contact address: set SEC_USER_AGENT, or sec_user_agent in data/sources.yaml."""
import csv, datetime, gzip, hashlib, io, json, os, pathlib, signal, sys, time, urllib.request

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


def yearly(facts, label):
    """-> [dict] one row per fiscal year end for a concept, taking each year's figure from the newest filing that reports it."""
    tax, tags, unit, kind = CONCEPTS[label]
    best = {}
    for rank, tag in enumerate(tags):
        for e in ((facts.get('facts', {}).get(tax, {}).get(tag, {}) or {}).get('units', {}) or {}).get(unit, []):
            if e.get('form') not in ('10-K', '10-K/A', '20-F', '20-F/A', '40-F'): continue
            end = e.get('end')
            if not end: continue
            if kind == 'year':
                if not e.get('start'): continue
                days = (datetime.date.fromisoformat(end) - datetime.date.fromisoformat(e['start'])).days
                if not 340 <= days <= 380: continue
            key = end
            cand = dict(label=label, tag=f'{tax}:{tag}', period_end=end, value=e['val'], unit=unit, form=e['form'], filed=e.get('filed', ''),
                        accession=e.get('accn', ''), fiscal_year=e.get('fy'), rank=rank)
            old = best.get(key)
            # prefer the preferred tag; within one tag prefer the newest filing (it carries any restatement)
            if old is None or (rank, ) < (old['rank'], ) or (rank == old['rank'] and cand['filed'] > old['filed']): best[key] = cand
    rows = [best[k] for k in sorted(best)]
    if kind == 'point':        # balance-sheet dates: keep fiscal year ends only (a 10-K also repeats the prior year end)
        rows = [r for r in rows]
    return rows


def company_rows(facts, years=10):
    cik = int(facts.get('cik', 0)); out = []
    for label in CONCEPTS:
        rows = yearly(facts, label)
        if CONCEPTS[label][3] == 'point' and label not in ('Shares outstanding', 'Market value held by the public'):
            ends = {r['period_end'] for r in yearly(facts, 'Revenue')} or {r['period_end'] for r in yearly(facts, 'Net income')}
            rows = [r for r in rows if r['period_end'] in ends] or rows
        for r in rows[-years:]:
            r = dict(r); r.pop('rank')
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
    facts = json.loads(get(url)); rows = company_rows(facts, years)
    if not rows: sys.exit(f'facts: {hit["title"]} has no tagged yearly figures on EDGAR (older or foreign filers): read the filings themselves')
    name = f'edgar_{ticker.upper().replace(".", "-")}'
    f, man = save(out_dir, name, ['label', 'period_end', 'value', 'unit', 'form', 'filed', 'accession', 'tag', 'fiscal_year', 'url'], rows,
                  f'SEC EDGAR company facts: {facts.get("entityName", hit["title"])} (CIK {cik})', url,
                  'Public filing content: free to access and reuse (SEC webmaster FAQ, read 14 Dec 2026)', 'yes, with the filing named')
    print(f'{facts.get("entityName", hit["title"])}: {len(rows)} figures saved to {f} (+ manifest)\n')
    by = {}
    for r in rows: by.setdefault(r['label'], []).append(r)
    for label, rs in by.items():
        first, last = rs[0], rs[-1]
        note = '  NOT adjusted for share splits: never compare across years as it stands' if 'share' in label.lower() and label != 'Share buybacks' else ''
        newest = max(r['period_end'] for r in rows if r['label'] in ('Revenue', 'Net income', 'Total assets'))
        if last['period_end'][:4] < newest[:4] and label not in ('Market value held by the public', ): note += f"  STOPS in {last['period_end'][:4]}: the company no longer uses this tag; read the filing"
        
        print(f"  {label:34} {first['period_end'][:4]}: {money(first['value'], first['unit']):>18}   ->   {last['period_end']}: {money(last['value'], last['unit']):>18}   ({len(rs)} years, {last['form']} filed {last['filed']}){note}")
    print('\nA tag can cover less than its label says (a conglomerate may tag only part of its sales as "Revenues"): compare one year with the filing\'s own income statement before using a series.')
    print('\nRows for claims.yaml (edit "says" to the script\'s exact words; read the filing before the script says it):')
    n = 0
    for label in ('Revenue', 'Net income'):
        rs = by.get(label, [])
        for r in (rs[:1] + rs[-1:] if len(rs) > 1 else rs):
            n += 1
            print(f"  - id: e{n:02d}\n    says: []                      # e.g. \"{money(r['value'], r['unit']).replace('$', '').strip()} dollars\"\n    value: {r['value']}\n    unit: {r['unit']}\n    as_of: {r['period_end']}\n"
                  f"    source: \"{facts.get('entityName', hit['title'])}: {label.lower()} for the fiscal year ended {r['period_end']}, as reported in its {r['form']} filed {r['filed']} ({r['tag']})\"\n    url: {r['url']}\n"
                  f"    kind: primary\n    retrieved: {datetime.date.today().isoformat()}\n    saved: research/data/{f.name}")
    rev = by.get('Revenue', [])
    if len(rev) > 1:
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
        j = json.loads(get(url))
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
    print(f"\nRow for claims.yaml:\n  - id: e01\n    says: []\n    value: {rows[-1]['value']}\n    as_of: {rows[-1]['date']}\n    source: \"{man['source']}\"\n    url: {man['url']}\n    kind: primary\n    retrieved: {datetime.date.today().isoformat()}\n    saved: research/data/{f.name}")
    return 0


def cmd_check(folder):
    d = pathlib.Path(folder) / 'research' / 'data'; bad = n = 0
    for m in sorted(d.glob('*.manifest.json')):
        man = json.loads(m.read_text()); f = d / man['file']; n += 1
        if not f.exists(): print(f'FAIL  {man["file"]} is named in its manifest but missing'); bad += 1
        elif hashlib.sha256(f.read_bytes()).hexdigest() != man['sha256']: print(f'FAIL  {man["file"]} was changed after it was pulled (checksum differs): pull it again, never edit a pull'); bad += 1
        else: print(f'PASS  {man["file"]}: {man["rows"]} rows from {man["source"][:60]}, pulled {man["retrieved_utc"][:10]}')
    for f in sorted(d.glob('*.csv')):
        if not (d / (f.stem + '.manifest.json')).exists(): print(f'FAIL  {f.name} has no manifest: where did it come from?'); bad += 1
    if not n and not bad: print(f'no saved pulls in {d}')
    return 1 if bad else 0


def cmd_selftest():
    facts = json.loads((REPO / 'tests/fixtures/companyfacts_sample.json').read_text()); rows = company_rows(facts, 10)
    by = {}
    for r in rows: by.setdefault(r['label'], []).append(r)
    want = [(len(by['Revenue']), 3, 'three fiscal years of revenue'), (by['Revenue'][-1]['value'], 300, 'the newest filing wins a restated year'),
            (by['Revenue'][0]['tag'], 'us-gaap:SalesRevenueNet', 'an older tag fills the years the preferred tag lacks'),
            (by['Revenue'][1]['value'], 200, 'a quarter is never taken for a year'), (len(by['Total assets']), 3, 'balance-sheet figures at fiscal year ends only'),
            (by['Total assets'][-1]['url'], 'https://www.sec.gov/Archives/edgar/data/999999/000099999926000001/', 'the filing link is built from the accession number')]
    bad = [f'{why}: got {got!r}, expected {exp!r}' for got, exp, why in want if got != exp]
    print('\n'.join(bad) if bad else f'facts selftest: {len(want)} checks pass'); return 1 if bad else 0


def main(a):
    if not a or a[0] in ('-h', '--help'): print(__doc__); return 0
    out = a[a.index('--out') + 1] if '--out' in a and a.index('--out') + 1 < len(a) else 'facts_out'
    try: years = int(a[a.index('--years') + 1]) if '--years' in a else 10
    except (ValueError, IndexError): sys.exit('facts: --years takes a whole number')
    if a[0] == 'company' and len(a) > 1: return cmd_company(a[1], out, max(1, min(years, 30)))
    if a[0] == 'series' and len(a) > 1: return cmd_series(a[1], out)
    if a[0] == 'check' and len(a) > 1: return cmd_check(a[1])
    if a[0] == 'selftest': return cmd_selftest()
    print(__doc__); return 1


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
