# Public data for facts (SEC EDGAR, US Treasury, BLS, FRED)

- **Id:** public-data · **Access:** API (plain HTTPS, read only) · **Plan:** free · **Owner project(s):** youtube-studio
- **Auth:** none for EDGAR, Treasury and FRED's CSV; BLS works without a key (10 years a call, a small daily allowance); a free registration key is optional (not set up). **Key location:** the tool reads only the environment variable `BLS_API_KEY`; if Albert registers one it is stored in Supabase `app_config.bls_api_key` and exported from there for the session. NEVER a value here.
- **Docs:** https://www.sec.gov/edgar/sec-api-documentation · https://fiscaldata.treasury.gov/api-documentation/ · https://www.bls.gov/developers/ · https://fred.stlouisfed.org/docs/api/fred/

## What we use it for
- The facts in our videos, pulled by us and kept with a manifest: `pipeline/facts/facts.py` (`data/SOURCES.md` says what may be shown).

## Endpoints we use
| Endpoint | Purpose | Pagination | Rate limit | Notes |
|---|---|---|---|---|
| `https://www.sec.gov/files/company_tickers.json` | ticker to company number (CIK) | none | 10 requests a second | needs a User-Agent with a contact |
| `https://data.sec.gov/api/xbrl/companyfacts/CIK##########.json` | every tagged figure a company has filed | none (one file, 1-5 MB) | 10 a second | figures can be restated: the tool takes each year from the newest filing |
| `https://api.fiscaldata.treasury.gov/.../debt_to_penny` | US federal debt, daily since 1993 | `page[number]`, `page[size]` up to 10,000: the tool follows every page | not stated | |
| `https://api.bls.gov/publicAPI/v2/timeseries/data/` (POST, the series id in the body) | one BLS series | 10 years a call without a key | 25 calls a day without a key, shared by address | worked on 14 Dec 2026 (CPI, 119 monthly rows) after one failure that day when the keyless allowance had run out; a free key in `BLS_API_KEY` avoids that |
| `https://fred.stlouisfed.org/graph/fredgraph.csv?id=<id>` | one FRED series as CSV | none | not stated | finding and checking only: see the licence note in data/SOURCES.md |

## Gotchas (each one cost us time)
- 14 Dec 2026: the tool's first version preferred the tag `RevenueFromContractWithCustomer...` and gave Berkshire $247.2 billion for 2025; its total, under `Revenues`, is $371.4 billion, and the series switched tags part-way. Now: one tag per series (sales: the largest filed for the newest year; everything else: the standard tag); an older tag is joined only when it matches in the years they share.
- 14 Dec 2026 (second review): "largest" applied to every label picked `ProfitLoss` and the wider equity tag, which also count minority owners' share (Berkshire 2025 profit $67.3 billion instead of $67.0 billion). Fixed the same day: only sales use "largest"; those two tags are a last resort and are never joined onto a series. Always compare one year with the filing.
- 14 Dec 2026: share counts and per-share figures are as each filing reported them, before later splits (NVIDIA 2015 against 2026).
- 14 Dec 2026: an old EDGAR `.txt` filing (before about 2001) starts with a "PRIVACY-ENHANCED MESSAGE" header that holds the SEC's public key; our secret scanner (gitleaks in CI) reads it as an API key and fails the build. It is not a secret. When keeping such a filing in `research/sources/`, cut that header block (everything before `<SEC-DOCUMENT>`) and say so in the copy's first line; the two copies kept for video 2 are listed by fingerprint in `.gitleaksignore`.
- An older year's figure comes from the newest filing that repeats it, so its "filed" date is later than the year.

## Health check
`python3 pipeline/facts/facts.py selftest` (no network) · `python3 scripts/check_feeds.py --only sec_edgar` · `python3 pipeline/facts/facts.py company NVDA --out /tmp/x`

## Handoff notes
- Set a real contact in `data/sources.yaml` (`sec_user_agent`) before heavy use: the SEC asks for one.

## Changelog
- 2026-12-14: added (EDGAR, Treasury, FRED and BLS each run once on real data; a free BLS key is optional)
